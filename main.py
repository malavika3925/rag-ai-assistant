from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from dotenv import load_dotenv
import os
import shutil

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vector_store = None
uploaded_files = []

class QuestionRequest(BaseModel):
    question: str

def process_pdf(file_path):
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(documents)
    return chunks

@app.get("/")
def home():
    return {"message": "RAG API is running!"}

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    global vector_store, uploaded_files

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    os.makedirs("uploaded_pdfs", exist_ok=True)
    file_path = f"uploaded_pdfs/{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    chunks = process_pdf(file_path)

    if vector_store is None:
        vector_store = FAISS.from_documents(chunks, embeddings)
    else:
        new_db = FAISS.from_documents(chunks, embeddings)
        vector_store.merge_from(new_db)

    uploaded_files.append({
        "filename": file.filename,
        "chunks": len(chunks)
    })

    return {
        "message": "PDF uploaded and processed successfully!",
        "filename": file.filename,
        "chunks_created": len(chunks)
    }

@app.post("/chat")
async def chat(request: QuestionRequest):
    global vector_store

    if vector_store is None:
        raise HTTPException(
            status_code=400,
            detail="No PDF uploaded yet. Please upload a PDF first."
        )

    llm = ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.1-8b-instant"
    )

    retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    prompt = ChatPromptTemplate.from_template("""
    You are a helpful assistant. Use the following context from the document to answer the question.
    If you don't know the answer from the context, say "I couldn't find that in the document."
    
    Context: {context}
    
    Question: {question}
    
    Answer:
    """)

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    answer = chain.invoke(request.question)

    source_docs = retriever.invoke(request.question)
    sources = []
    for doc in source_docs:
        sources.append({
            "page": doc.metadata.get("page", "?"),
            "content": doc.page_content[:150]
        })

    return {
        "answer": answer,
        "sources": sources
    }

@app.get("/documents")
def get_documents():
    return {"documents": uploaded_files}