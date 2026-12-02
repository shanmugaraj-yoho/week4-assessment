import os
import sqlite3
from typing import Literal
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import chromadb
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY_2"))
app = FastAPI(title="RAG & Agent Assistant API")

# ChromaDB Setup
CHROMA_DIR = "./chroma_db"
COLLECTION_NAME = "product_manual"

chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)
collection = chroma_client.get_collection(name=COLLECTION_NAME)

def embed_query(text: str) -> list[float]:
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
    )
    return response.embeddings[0].values

def retrieve_top_k(query: str, k: int = 3, max_distance: float = 0.45) -> list[dict]:
    query_embedding = embed_query(query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    chunks = []
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    dists = results["distances"][0]

    for doc, meta, dist in zip(docs, metas, dists):
        if dist <= max_distance:
            chunks.append({"text": doc, "page": meta.get("page"), "distance": round(dist, 4)})
    return chunks



CRM_DB = {
    1: {"customer_id": 1, "name": "Alice Chen", "plan": "Basic", "status": "Active"},
    2: {"customer_id": 2, "name": "Marcus Vance", "plan": "Premium", "status": "Active"},
    3: {"customer_id": 3, "name": "Priya Nair", "plan": "Enterprise", "status": "Past Due"},
}

def init_orders_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            item TEXT,
            status TEXT
        )
    """)
    cursor.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?)",
        [
            (1041, 1, "Wireless Keyboard", "Delivered"),
            (1042, 2, "SmartHub X1", "Out for delivery"),
            (1043, 3, "USB-C Dock", "Processing"),
        ],
    )
    conn.commit()
    return conn

DB_CONN = init_orders_db()

def get_customer(customer_id: int) -> dict:
    """Look up a customer's profile and subscription plan from the CRM by customer_id."""
    customer = CRM_DB.get(customer_id)
    if not customer:
        return {"status": "error", "message": f"Customer ID {customer_id} not found."}
    return {"status": "success", "data": customer}

def get_order_status(order_id: int) -> dict:
    """Look up the shipping and fulfillment status of an order from the database by order_id."""
    cursor = DB_CONN.cursor()
    cursor.execute(
        "SELECT order_id, customer_id, item, status FROM orders WHERE order_id = ?",
        (order_id,),
    )
    row = cursor.fetchone()
    if not row:
        return {"status": "error", "message": f"Order ID {order_id} not found."}
    return {
        "status": "success",
        "data": {
            "order_id": row[0],
            "customer_id": row[1],
            "item": row[2],
            "order_status": row[3],
        },
    }

def search_product_manual(question: str) -> dict:
    """Search the CloudSync Pro & SmartHub X1 product manual for setup, troubleshooting, reset instructions, plans, API limits, or warranty info."""
    chunks = retrieve_top_k(question, k=3)
    return {"status": "success", "retrieved_chunks": chunks}


# Request / Response Schemas
class AskRequest(BaseModel):
    question: str

class SourceItem(BaseModel):
    page: int

class AskResponse(BaseModel):
    answer: str
    sources: list[SourceItem]

class ClassifyRequest(BaseModel):
    ticket: str

class ClassifyResponse(BaseModel):
    category: Literal["Billing", "Technical", "Account"]

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str
    tools_used: list[str]


# Endpoints
ANTI_HALLUCINATION_SYSTEM_PROMPT = """You are a strict technical documentation assistant.
Answer the user's question using ONLY the provided context passages below.
Rules:
1. Do NOT use any outside knowledge, assumptions, or extrapolations.
2. If the exact answer is not explicitly stated in the provided context, you MUST reply with exactly: I don't know.
3. Keep your answer concise, factual, and grounded in the text."""
import re

ANTI_HALLUCINATION_SYSTEM_PROMPT = """You are a strict technical documentation assistant.
Answer the user's question using ONLY the provided context passages below.
Rules:
1. Do NOT use outside knowledge or assumptions.
2. Cite the page number inline like [Page 7] for every fact you use.
3. If the exact answer is not explicitly stated in the provided context, reply with ONLY: I don't know."""

@app.post("/ask", response_model=AskResponse)
def ask_manual(payload: AskRequest):
    chunks = retrieve_top_k(payload.question, k=3, max_distance=0.45)
    if not chunks:
        return AskResponse(answer="I don't know.", sources=[])

    formatted_context = "\n\n".join(
        [f"[Page {c['page']}]: {c['text']}" for c in chunks]
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Context:\n{formatted_context}\n\nQuestion: {payload.question}\nAnswer:",
        config=types.GenerateContentConfig(
            system_instruction=ANTI_HALLUCINATION_SYSTEM_PROMPT,
            temperature=0.0,
        ),
    )

    answer_text = response.text.strip()
    if answer_text.lower().startswith("i don't know"):
        return AskResponse(answer="I don't know.", sources=[])

    # Extract only the page numbers actually cited by the model (fallback to top chunk)
    cited_pages = [int(p) for p in dict.fromkeys(re.findall(r"\[Page\s+(\d+)\]", answer_text))]
    if not cited_pages:
        cited_pages = [chunks["page"]]

    clean_answer = re.sub(r"\s*\[Page\s+\d+\]", "", answer_text).strip()
    return AskResponse(
        answer=clean_answer,
        sources=[SourceItem(page=p) for p in cited_pages],
    )



@app.post("/classify", response_model=ClassifyResponse)
def classify_ticket(payload: ClassifyRequest):
    prompt_path = "prompts/classifier_v2.txt"
    if not os.path.exists(prompt_path):
        raise HTTPException(status_code=500, detail="prompts/classifier_v2.txt not found.")

    with open(prompt_path, "r", encoding="utf-8") as f:
        template = f.read()

    prompt = template.replace("{{ticket}}", payload.ticket)

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.0),
    )

    category = response.text.strip().rstrip(".")
    if category not in ("Billing", "Technical", "Account"):
        raise HTTPException(status_code=500, detail=f"Unexpected classification output: {category}")

    return ClassifyResponse(category=category)


@app.post("/chat", response_model=ChatResponse)
def unified_chat(payload: ChatRequest):
    tool_map = {
        "get_customer": get_customer,
        "get_order_status": get_order_status,
        "search_product_manual": search_product_manual,
    }

    config = types.GenerateContentConfig(
        system_instruction=(
            "You are a customer support assistant. Use get_customer and get_order_status for "
            "account/order lookups, and use search_product_manual for product documentation questions. "
            "Only answer product questions from the retrieved manual chunks; if not found, say \"I don't know.\""
        ),
        tools=[get_customer, get_order_status, search_product_manual],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0.0,
    )

    contents = [types.Content(role="user", parts=[types.Part.from_text(text=payload.message)])]
    tools_used = []

    while True:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=config,
        )

        if not response.function_calls:
            return ChatResponse(reply=response.text.strip(), tools_used=tools_used)

        contents.append(response.candidates[0].content)
        response_parts = []

        for call in response.function_calls:
            tools_used.append(f"{call.name}({call.args})")
            func = tool_map.get(call.name)
            result = func(**call.args) if func else {"status": "error", "message": "Unknown tool"}

            response_parts.append(
                types.Part.from_function_response(name=call.name, response=result)
            )

        contents.append(types.Content(role="user", parts=response_parts))
