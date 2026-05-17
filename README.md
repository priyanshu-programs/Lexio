# ⚡ Lexio — AI Document Chatbot

> Upload PDFs. Ask questions. Get source-cited answers — powered by RAG.

Lexio is an intelligent document assistant that uses **Retrieval-Augmented Generation (RAG)** to read, understand, and answer questions from your uploaded PDF documents. Every answer is grounded in your content with exact source citations.

## Architecture

```
PDF Upload → PyPDF Parsing → Recursive Chunking → Embedding (OpenAI)
    → FAISS Vector Store → Similarity Retrieval → LLM Synthesis → Answer + Sources
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Framework** | Streamlit |
| **LLM Orchestration** | LangChain |
| **Vector Store** | FAISS |
| **LLM Provider** | OpenRouter (Llama 3, GPT-4o, Claude, Gemini) |
| **Embeddings** | OpenAI text-embedding-3-small |
| **PDF Parsing** | PyPDF |
| **Language** | Python 3.10+ |

## Features

- 📄 **Multi-PDF Upload** — Ingest multiple documents simultaneously
- 🔍 **Semantic Search** — FAISS-powered vector retrieval in milliseconds
- 📎 **Source Citations** — Every answer cites exact page numbers
- 🧠 **Multi-Model Support** — Switch between Llama 3, GPT-4o, Claude, Gemini
- 🔒 **Privacy-First** — Documents processed in-session only
- ⚡ **Streaming Responses** — Real-time token generation

## Quick Start

```bash
# Clone
git clone https://github.com/YOUR_USERNAME/lexio-rag-chatbot.git
cd lexio-rag-chatbot

# Install
pip install -r requirements.txt

# Run
streamlit run app.py
```

## Environment Variables

Create a `.env` file:

```env
OPENROUTER_API_KEY=your_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=meta-llama/llama-3-70b-instruct
```

## License

MIT
