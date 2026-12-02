import os
import time
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import chromadb
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY_2"))

PDF_PATH = "product_manual.pdf"
CHROMA_DIR = "./chroma_db"
COLLECTION_NAME = "product_manual"

def embed_texts(texts: list[str]) -> list[list[float]]:
    """Generate embeddings using Gemini's embedding model."""
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
    )
    return [embedding.values for embedding in response.embeddings]

def ingest_pdf(pdf_path: str):
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(
            f"PDF not found at '{pdf_path}'. Run 'python create_pdf.py' first."
        )

    reader = PdfReader(pdf_path)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50,
    )

    chunks = []
    metadatas = []
    ids = []

    for page_idx, page in enumerate(reader.pages):
        page_num = page_idx + 1
        raw_text = page.extract_text() or ""

        if not raw_text.strip():
            continue

        page_chunks = splitter.split_text(raw_text)
        for chunk_idx, chunk in enumerate(page_chunks):
            chunks.append(chunk)
            metadatas.append({"page": page_num, "source": pdf_path})
            ids.append(f"page_{page_num}_chunk_{chunk_idx}")

    print(f"Loaded {len(reader.pages)} pages and created {len(chunks)} chunks.")

    # Initialize ChromaDB collection
    chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)

    # Reset collection if re-running ingestion to prevent duplicate IDs
    try:
        chroma_client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass

    collection = chroma_client.create_collection(name=COLLECTION_NAME)

    #Embed in small batches and store in Chroma with page metadata
    batch_size = 20
    for i in range(0, len(chunks), batch_size):
        batch_texts = chunks[i : i + batch_size]
        batch_metas = metadatas[i : i + batch_size]
        batch_ids = ids[i : i + batch_size]

        batch_embeddings = embed_texts(batch_texts)

        collection.add(
            ids=batch_ids,
            documents=batch_texts,
            embeddings=batch_embeddings,
            metadatas=batch_metas,
        )
        time.sleep(1) 

    print(f"Successfully stored {collection.count()} chunks in Chroma at '{CHROMA_DIR}'.")

if __name__ == "__main__":
    ingest_pdf(PDF_PATH)
