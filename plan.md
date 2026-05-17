# LEXIO — RAG Document Chatbot | Hyper-Detailed Build Plan

> **Purpose:** Ingest PDF documents → embed into FAISS vector store → retrieve context-aware answers via OpenRouter API through a LangChain pipeline → deploy as a live Streamlit web app.

---

## PHASE 0 — ENVIRONMENT & TOOLCHAIN SETUP

### 0.1 System Prerequisites
- [ ] Verify Python 3.10+ installed (`python --version`)
- [ ] Verify pip is up to date (`python -m pip install --upgrade pip`)
- [ ] Verify Git installed (`git --version`)
- [ ] Create project root directory: `Lexio/`

### 0.2 Repository Initialization
- [ ] `git init` inside `Lexio/`
- [ ] Create `.gitignore` with entries:
  ```
  __pycache__/
  *.pyc
  .env
  venv/
  .venv/
  vectorstore/
  uploads/
  *.faiss
  *.pkl
  .streamlit/secrets.toml
  ```
- [ ] Initial commit: `git add . && git commit -m "chore: init repo"`

### 0.3 Virtual Environment
- [ ] Create venv: `python -m venv venv`
- [ ] Activate: `venv\Scripts\activate` (Windows)
- [ ] Create `requirements.txt`:
  ```
  streamlit>=1.35.0
  langchain>=0.2.0
  langchain-community>=0.2.0
  langchain-openai>=0.1.0
  faiss-cpu>=1.8.0
  pypdf>=4.0.0
  python-dotenv>=1.0.0
  tiktoken>=0.7.0
  openai>=1.30.0
  ```
- [ ] `pip install -r requirements.txt`

### 0.4 Environment Variables
- [ ] Create `.env` file:
  ```
  OPENROUTER_API_KEY=your_key_here
  OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
  OPENROUTER_MODEL=meta-llama/llama-3-70b-instruct
  EMBEDDING_MODEL=text-embedding-3-small
  ```
- [ ] Create `.streamlit/secrets.toml` (for Streamlit Cloud):
  ```toml
  OPENROUTER_API_KEY = "your_key_here"
  ```

### 0.5 Project Directory Structure
- [ ] Scaffold the full directory tree:
  ```
  Lexio/
  ├── .env
  ├── .gitignore
  ├── .streamlit/
  │   ├── config.toml
  │   └── secrets.toml
  ├── requirements.txt
  ├── app.py                  # Streamlit entry point
  ├── src/
  │   ├── __init__.py
  │   ├── document_loader.py  # PDF ingestion
  │   ├── text_splitter.py    # Chunking logic
  │   ├── embeddings.py       # Embedding generation
  │   ├── vectorstore.py      # FAISS store CRUD
  │   ├── retriever.py        # Retrieval chain
  │   ├── llm.py              # OpenRouter LLM wrapper
  │   ├── chain.py            # LangChain RAG pipeline
  │   └── config.py           # Centralized config
  ├── vectorstore/            # Persisted FAISS index (gitignored)
  ├── uploads/                # Uploaded PDFs (gitignored)
  ├── assets/
  │   └── logo.png
  └── README.md
  ```

---

## PHASE 1 — CORE INFRASTRUCTURE

### 1.1 Configuration Module (`src/config.py`)
- [ ] Load env vars from `.env` using `python-dotenv`
- [ ] Define constants:
  - `OPENROUTER_API_KEY`
  - `OPENROUTER_BASE_URL`
  - `OPENROUTER_MODEL`
  - `EMBEDDING_MODEL`
  - `CHUNK_SIZE = 1000`
  - `CHUNK_OVERLAP = 200`
  - `TOP_K_RESULTS = 4`
  - `VECTORSTORE_PATH = "vectorstore/"`
  - `UPLOAD_DIR = "uploads/"`
- [ ] Add Streamlit Cloud fallback: read from `st.secrets` if `.env` missing
- [ ] Validate all required keys present; raise clear errors if missing

### 1.2 PDF Document Loader (`src/document_loader.py`)
- [ ] Import `PyPDFLoader` from `langchain_community.document_loaders`
- [ ] Function: `load_pdf(file_path: str) -> list[Document]`
  - Accept a file path string
  - Instantiate `PyPDFLoader(file_path)`
  - Call `.load()` to get list of `Document` objects
  - Each Document has `.page_content` (text) and `.metadata` (page number, source)
  - Return the list
- [ ] Function: `load_uploaded_file(uploaded_file) -> list[Document]`
  - Accept Streamlit `UploadedFile` object
  - Write to temp file in `uploads/` directory
  - Call `load_pdf()` on the temp path
  - Return documents
- [ ] Error handling: catch `FileNotFoundError`, corrupt PDF errors
- [ ] Logging: print number of pages loaded

### 1.3 Text Splitter (`src/text_splitter.py`)
- [ ] Import `RecursiveCharacterTextSplitter` from `langchain.text_splitter`
- [ ] Function: `split_documents(documents: list[Document]) -> list[Document]`
  - Instantiate splitter with `chunk_size=CHUNK_SIZE`, `chunk_overlap=CHUNK_OVERLAP`
  - Separators: `["\n\n", "\n", ". ", " ", ""]`
  - Call `.split_documents(documents)`
  - Return chunks
- [ ] Log: total chunks created and average chunk length

### 1.4 Embedding Generator (`src/embeddings.py`)
- [ ] Import `OpenAIEmbeddings` from `langchain_openai`
- [ ] Function: `get_embeddings() -> OpenAIEmbeddings`
  - Instantiate with:
    - `model=EMBEDDING_MODEL`
    - `openai_api_key=OPENROUTER_API_KEY`
    - `openai_api_base=OPENROUTER_BASE_URL`
  - Return the embeddings instance
- [ ] **Fallback option:** If OpenRouter doesn't support embeddings, use HuggingFace local embeddings:
  - `from langchain_community.embeddings import HuggingFaceEmbeddings`
  - Model: `sentence-transformers/all-MiniLM-L6-v2`
  - Add `sentence-transformers` to `requirements.txt`

### 1.5 FAISS Vector Store (`src/vectorstore.py`)
- [ ] Import `FAISS` from `langchain_community.vectorstores`
- [ ] Function: `create_vectorstore(chunks, embeddings) -> FAISS`
  - `FAISS.from_documents(chunks, embeddings)`
  - Save to disk: `.save_local(VECTORSTORE_PATH)`
  - Return the store
- [ ] Function: `load_vectorstore(embeddings) -> FAISS`
  - Check if `VECTORSTORE_PATH` exists
  - `FAISS.load_local(VECTORSTORE_PATH, embeddings, allow_dangerous_deserialization=True)`
  - Return the store
- [ ] Function: `add_to_vectorstore(store, new_chunks, embeddings)`
  - `store.add_documents(new_chunks)`
  - Re-save to disk
- [ ] Function: `delete_vectorstore()`
  - Remove all files in `VECTORSTORE_PATH`

---

## PHASE 2 — RAG PIPELINE

### 2.1 LLM Wrapper (`src/llm.py`)
- [ ] Import `ChatOpenAI` from `langchain_openai`
- [ ] Function: `get_llm() -> ChatOpenAI`
  - Instantiate with:
    - `model=OPENROUTER_MODEL`
    - `openai_api_key=OPENROUTER_API_KEY`
    - `openai_api_base=OPENROUTER_BASE_URL`
    - `temperature=0.3`
    - `max_tokens=1024`
    - `default_headers={"HTTP-Referer": "https://lexio.streamlit.app", "X-Title": "Lexio"}`
  - Return the LLM instance
- [ ] Test: send a simple prompt and verify response

### 2.2 Retriever (`src/retriever.py`)
- [ ] Function: `get_retriever(vectorstore) -> VectorStoreRetriever`
  - `vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": TOP_K_RESULTS})`
  - Return the retriever
- [ ] **Optional MMR variant:**
  - `search_type="mmr"` for diversity in retrieved chunks
  - `search_kwargs={"k": TOP_K_RESULTS, "fetch_k": 10}`

### 2.3 RAG Chain (`src/chain.py`)
- [ ] Import:
  - `ChatPromptTemplate` from `langchain_core.prompts`
  - `create_retrieval_chain` from `langchain.chains`
  - `create_stuff_documents_chain` from `langchain.chains.combine_documents`
- [ ] Define system prompt template:
  ```
  You are Lexio, an intelligent document assistant. Answer questions
  based ONLY on the provided context. If the answer is not in the
  context, say "I don't have enough information in the uploaded
  documents to answer that."

  Context: {context}

  Question: {input}
  ```
- [ ] Function: `build_rag_chain(retriever, llm)`
  - Create prompt template
  - `combine_docs_chain = create_stuff_documents_chain(llm, prompt)`
  - `rag_chain = create_retrieval_chain(retriever, combine_docs_chain)`
  - Return `rag_chain`
- [ ] Function: `ask(chain, question: str) -> dict`
  - `response = chain.invoke({"input": question})`
  - Return `{"answer": response["answer"], "sources": response["context"]}`

### 2.4 Pipeline Integration Test
- [ ] Create `tests/test_pipeline.py`
- [ ] Test: load a sample PDF → split → embed → store → retrieve → answer
- [ ] Validate end-to-end flow works before building UI

---

## PHASE 3 — STREAMLIT UI (`app.py`)

### 3.1 Page Config & Styling
- [ ] `st.set_page_config(page_title="Lexio", page_icon="📄", layout="wide")`
- [ ] Custom CSS via `st.markdown()`:
  - Dark theme background: `#0A0A14`
  - Accent color: `#7B61FF` (purple)
  - Chat bubble styling
  - File uploader styling
  - Custom scrollbar
  - Font: Inter from Google Fonts

### 3.2 Session State Initialization
- [ ] Initialize keys in `st.session_state`:
  - `chat_history: list[dict]` — stores `{"role": "user"|"assistant", "content": str}`
  - `vectorstore: FAISS | None`
  - `chain: RunnableSequence | None`
  - `documents_loaded: bool`
  - `uploaded_files: list[str]` — names of uploaded files

### 3.3 Sidebar — Document Upload Panel
- [ ] `st.sidebar.header("📁 Document Manager")`
- [ ] `st.sidebar.file_uploader()`:
  - `type=["pdf"]`
  - `accept_multiple_files=True`
  - `label="Upload PDF Documents"`
- [ ] On upload:
  1. Save each file to `uploads/`
  2. Call `load_uploaded_file()` for each
  3. Call `split_documents()` on combined docs
  4. Call `create_vectorstore()` or `add_to_vectorstore()`
  5. Build RAG chain
  6. Store in session state
  7. Show success message with file count and chunk count
- [ ] Display list of uploaded files with remove option
- [ ] "Clear All Documents" button → wipes vectorstore + session state
- [ ] Status indicator: "🟢 Ready" or "🔴 No documents loaded"

### 3.4 Main Chat Interface
- [ ] Display chat history using `st.chat_message()` loop
- [ ] `st.chat_input("Ask Lexio anything about your documents...")`
- [ ] On user input:
  1. Append user message to `chat_history`
  2. Display user message
  3. Show `st.spinner("Thinking...")` or streaming indicator
  4. Call `ask(chain, question)`
  5. Append assistant response to `chat_history`
  6. Display assistant response
- [ ] If no documents loaded, show informational prompt instead

### 3.5 Source Citations
- [ ] After each answer, show expandable section:
  - `with st.expander("📎 Sources"):`
  - List source document chunks with page numbers
  - Format: `"Page X — [first 200 chars of chunk]..."`

### 3.6 Additional UI Elements
- [ ] Header area: Lexio logo + tagline
- [ ] Welcome message on first load (no chat history)
- [ ] "New Chat" button to clear chat history but keep documents
- [ ] Token/cost estimation display (optional)

---

## PHASE 4 — ERROR HANDLING & EDGE CASES

### 4.1 Upload Errors
- [ ] Max file size check (e.g., 50MB per file)
- [ ] Reject non-PDF files with friendly message
- [ ] Handle corrupt/encrypted PDFs gracefully
- [ ] Handle empty PDFs (no extractable text)

### 4.2 API Errors
- [ ] Catch `openai.AuthenticationError` → prompt user to check API key
- [ ] Catch `openai.RateLimitError` → show "Rate limited, try again shortly"
- [ ] Catch `openai.APIConnectionError` → show "Connection issue"
- [ ] Catch generic exceptions with traceback logging
- [ ] Implement retry logic with exponential backoff (3 retries)

### 4.3 Vectorstore Errors
- [ ] Handle FAISS deserialization failures
- [ ] Handle disk write failures (permissions, space)
- [ ] Validate vectorstore integrity before querying

### 4.4 Input Validation
- [ ] Reject empty queries
- [ ] Truncate extremely long queries (>2000 chars)
- [ ] Sanitize user input (strip leading/trailing whitespace)

---

## PHASE 5 — POLISH & OPTIMIZATION

### 5.1 Caching
- [ ] Use `@st.cache_resource` for:
  - Embedding model initialization
  - LLM initialization
- [ ] Use `@st.cache_data` for:
  - Document loading (hash by filename + size)

### 5.2 Streaming Responses
- [ ] Enable streaming from LLM: `streaming=True` in `ChatOpenAI`
- [ ] Use `st.write_stream()` or manual token-by-token display
- [ ] Show real-time token generation in the chat

### 5.3 Chat History Export
- [ ] Button to download chat as `.txt` or `.md`
- [ ] Format: timestamp + role + message

### 5.4 Multi-Model Support
- [ ] Sidebar dropdown for model selection:
  - `meta-llama/llama-3-70b-instruct`
  - `google/gemini-pro`
  - `anthropic/claude-3-haiku`
  - `openai/gpt-4o-mini`
- [ ] Dynamically update `OPENROUTER_MODEL` from selection

### 5.5 README.md
- [ ] Project title + badges
- [ ] Architecture diagram (Mermaid)
- [ ] Features list
- [ ] Tech stack
- [ ] Local setup instructions
- [ ] Environment variables table
- [ ] Screenshots
- [ ] Deployment guide
- [ ] License

---

## PHASE 6 — DEPLOYMENT TO STREAMLIT CLOUD

### 6.1 Pre-Deployment Checklist
- [ ] Verify `requirements.txt` has all deps pinned
- [ ] Verify `.streamlit/config.toml` exists:
  ```toml
  [theme]
  primaryColor = "#7B61FF"
  backgroundColor = "#0A0A14"
  secondaryBackgroundColor = "#1A1A2E"
  textColor = "#FFFFFF"
  ```
- [ ] Verify no hardcoded secrets in source code
- [ ] Verify `.gitignore` excludes `.env`, `vectorstore/`, `uploads/`
- [ ] Test locally: `streamlit run app.py`

### 6.2 GitHub Push
- [ ] Create GitHub repo: `lexio-rag-chatbot`
- [ ] `git remote add origin https://github.com/<username>/lexio-rag-chatbot.git`
- [ ] `git add . && git commit -m "feat: complete Lexio RAG chatbot"`
- [ ] `git push -u origin main`

### 6.3 Streamlit Cloud Deployment
- [ ] Go to [share.streamlit.io](https://share.streamlit.io)
- [ ] Connect GitHub account
- [ ] Select repo: `lexio-rag-chatbot`
- [ ] Set main file: `app.py`
- [ ] Set Python version: `3.10`
- [ ] Add secrets in Streamlit Cloud dashboard:
  - `OPENROUTER_API_KEY`
- [ ] Deploy and verify live URL

### 6.4 Post-Deployment Verification
- [ ] Test PDF upload on live site
- [ ] Test question answering
- [ ] Test error states (no docs, bad query)
- [ ] Verify secrets are not exposed in UI
- [ ] Share live link

---

## ARCHITECTURE DIAGRAM

```
┌──────────────────────────────────────────────────────┐
│                   STREAMLIT UI                       │
│  ┌──────────┐  ┌────────────────┐  ┌─────────────┐  │
│  │  Sidebar  │  │  Chat Window   │  │   Sources   │  │
│  │  Upload   │  │  User ↔ Lexio  │  │  Expander   │  │
│  └─────┬────┘  └───────┬────────┘  └─────────────┘  │
│        │               │                             │
└────────┼───────────────┼─────────────────────────────┘
         │               │
    ┌────▼────┐    ┌─────▼──────┐
    │  PDF    │    │  RAG Chain │
    │ Loader  │    │ (LangChain)│
    └────┬────┘    └─────┬──────┘
         │               │
    ┌────▼────┐    ┌─────▼──────────────┐
    │  Text   │    │     Retriever      │
    │Splitter │    │  (Similarity / MMR)│
    └────┬────┘    └─────┬──────────────┘
         │               │
    ┌────▼────────────────▼──────┐
    │      FAISS Vector Store    │
    │   (Local / Persisted)      │
    └────────────┬───────────────┘
                 │
    ┌────────────▼───────────────┐
    │    Embeddings (OpenAI /    │
    │    HuggingFace Local)      │
    └────────────────────────────┘
                 │
    ┌────────────▼───────────────┐
    │   OpenRouter API (LLM)    │
    │  Llama 3 / GPT / Claude   │
    └────────────────────────────┘
```

---

## FILE → TASK MAPPING (AGENTIC REFERENCE)

| File | Phase | Dependencies | Description |
|------|-------|-------------|-------------|
| `src/config.py` | 1.1 | `.env` | Centralized configuration loader |
| `src/document_loader.py` | 1.2 | `config.py`, `pypdf` | PDF ingestion module |
| `src/text_splitter.py` | 1.3 | `config.py`, `langchain` | Recursive chunking |
| `src/embeddings.py` | 1.4 | `config.py`, `langchain_openai` | Embedding model factory |
| `src/vectorstore.py` | 1.5 | `embeddings.py`, `faiss-cpu` | FAISS CRUD operations |
| `src/llm.py` | 2.1 | `config.py`, `langchain_openai` | OpenRouter LLM wrapper |
| `src/retriever.py` | 2.2 | `vectorstore.py` | Retrieval interface |
| `src/chain.py` | 2.3 | `llm.py`, `retriever.py` | Full RAG chain assembly |
| `app.py` | 3.x | All `src/` modules | Streamlit UI entry point |
| `README.md` | 5.5 | — | Documentation |

---

## EXECUTION ORDER (FOR AGENTS)

```
PHASE 0 (setup)
  └→ PHASE 1 (core modules, build in order: 1.1 → 1.2 → 1.3 → 1.4 → 1.5)
       └→ PHASE 2 (RAG pipeline, build in order: 2.1 → 2.2 → 2.3 → 2.4)
            └→ PHASE 3 (UI, build in order: 3.1 → 3.2 → 3.3 → 3.4 → 3.5 → 3.6)
                 └→ PHASE 4 (error handling, can be done in parallel across 4.1–4.4)
                      └→ PHASE 5 (polish, can be done in parallel across 5.1–5.5)
                           └→ PHASE 6 (deploy, strictly sequential: 6.1 → 6.2 → 6.3 → 6.4)
```

> **Parallelization Notes:**
> - Phases 0–3 are strictly sequential (each depends on the previous).
> - Phase 4 subtasks (4.1–4.4) can run in parallel.
> - Phase 5 subtasks (5.1–5.5) can run in parallel.
> - Phase 6 is strictly sequential.

---

## SUCCESS CRITERIA

- [ ] User can upload one or more PDFs via the UI
- [ ] Documents are chunked and embedded into FAISS
- [ ] User can ask natural language questions in the chat
- [ ] Answers are sourced exclusively from uploaded document context
- [ ] Source citations are displayed with page numbers
- [ ] App is deployed and accessible via a public Streamlit Cloud URL
- [ ] No API keys or secrets are exposed in the frontend
- [ ] Error states are handled gracefully with user-friendly messages
