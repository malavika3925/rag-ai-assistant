# RAG AI Knowledge Assistant

An AI-powered document Q&A system that lets you upload PDFs and ask questions about them using natural language.

## Demo
Upload any PDF → Ask questions → Get AI answers with page citations

## Features
- Upload multiple PDF documents
- AI-powered semantic search
- Answers with page number citations
- Clean chat interface

## Tech Stack
- **Frontend:** Next.js, Tailwind CSS
- **Backend:** FastAPI, Python
- **AI:** LangChain, Groq (Llama 3.1), HuggingFace Embeddings
- **Vector Store:** FAISS

## Setup

### Backend
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Architecture
1. PDF uploaded → split into chunks
2. Chunks converted to embeddings using HuggingFace
3. Embeddings stored in FAISS vector database
4. User question → semantic search → top 3 relevant chunks retrieved
5. Chunks + question sent to Llama AI → answer generated with citations
