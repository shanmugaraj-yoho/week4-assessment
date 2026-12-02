# Week 4 Assessment 

## Project Structure

```text
Week-4-Assessment/
├── .env                        # API keys (ignored by Git)
├── .gitignore
├── README.md
├── task-1/
│   ├── golden.jsonl            # 12 labeled support tickets (Billing, Technical, Account)
│   ├── eval.py                 # Temperature-0 evaluation script comparing v1 vs v2
│   └── prompts/
│       ├── classifier_v1.txt   # Minimal baseline prompt
│       └── classifier_v2.txt   # Structured 6-part prompt (Role, Context, Task, Format, Constraints, Examples)
├── task-2/
│   └── extract.py              # Pydantic TicketInfo extraction with 3-attempt validation retry loop
├── task-3/
│   └── tools_demo.py           # Parallel tool calling (CRM dict + SQLite orders) & error handling
└── task-4/
    ├── create_pdf.py           # Generates the 8-page product_manual.pdf
    ├── product_manual.pdf      # CloudSync Pro & SmartHub X1 Product Manual
    ├── ingest.py               # Splits PDF (512/50) and stores embeddings in ChromaDB
    ├── main.py                 # FastAPI server (/ask, /classify, /chat)
    └── test_rag.py             # Test suite (6 answerable + 4 unanswerable + /classify + /chat)
```




### Task 1: Prompt Engineering & Golden Dataset Evaluation
Evaluates `classifier_v1.txt` vs `classifier_v2.txt` across 12 tickets at `temperature=0`.
```bash
cd task-1
python eval.py
```
* **Result:** `v1: 8/12 (66%)` → `v2: 11/12 (91%)` (`+25%` accuracy improvement).

### Task 2: Structured Output with Pydantic Validation & Retries
Extracts `TicketInfo` (`customer_name`, `product`, `issue_type`, `urgency` 1–5, `summary`) using JSON mode and feeds `ValidationError` messages back to the model up to 3 times.
```bash
cd task-2
python extract.py
```

### Task 3: Multi-Tool Calling & Safe Error Handling
Tests parallel tool execution (`get_customer` + `get_order_status`) and gracefully handles unknown IDs and non-existent tool names.
```bash
cd task-3
python tools_demo.py
```
---For Task-4 used Python 3.12---
### Task 4: RAG Assistant API
1. **Generate the PDF and ingest chunks (`chunk_size=512`, `chunk_overlap=50`) into ChromaDB:**
   ```bash
   cd task-4
   python create_pdf.py
   python ingest.py
   ```
2. **Start the FastAPI server:**
   ```bash
   uvicorn main:app --reload
   ```
3. **Run the evaluation test suite (in a second terminal):**
   ```bash
   python test_rag.py
   ```

---

## API Endpoints (Task 4)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/ask` | Retrieves top-3 manual chunks from ChromaDB and answers strictly from context with page citations (or `"I don't know."`). |
| `POST` | `/classify` | Classifies a customer ticket into `Billing`, `Technical`, or `Account` using `classifier_v2.txt`. |
| `POST` | `/chat` | Unified agent combining CRM/Order tools and `search_product_manual` RAG retrieval. |

---

## Task 4 Failure Analysis & Fix

* **Observed Issue (Retrieval & Citation Noise):**
  1. ChromaDB always returns `top_k=3` chunks even for unanswerable questions, causing irrelevant pages to be passed to the prompt and returned in `sources`.
  2. Splitting text at `512` characters occasionally separated section headers from sub-bullet rules, reducing retrieval relevance on specific terms.
* **Classification:** **Retrieval Failure** (lack of similarity filtering) + **Citation Post-Processing Failure**.
* **Applied Fix:**
  1. Added a cosine distance threshold (`max_distance=0.45`) in `retrieve_top_k()` to discard low-similarity chunks before generation.
  2. Updated the `/ask` prompt to cite `[Page X]` inline and filtered `sources` to return only the exact page numbers cited in the answer (returning `[]` when the answer is `"I don't know."`).
