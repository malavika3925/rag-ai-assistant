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

load_dotenv()

def load_and_process_pdf(pdf_path):
    print("Loading PDF...")
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    print(f"Loaded {len(documents)} pages")
    print("Splitting into chunks...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks")
    return chunks

def create_vector_store(chunks):
    print("Creating embeddings...")
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )
    db = FAISS.from_documents(chunks, embeddings)
    db.save_local("./faiss_db")
    print("Vector store created!")
    return db

def ask_question(db, question):
    llm = ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.1-8b-instant"
    )
    retriever = db.as_retriever(search_kwargs={"k": 3})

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

    print("\n--- ANSWER ---")
    answer = chain.invoke(question)
    print(answer)

    print("\n--- SOURCES ---")
    source_docs = retriever.invoke(question)
    for doc in source_docs:
        print(f"Page {doc.metadata.get('page', '?')}: {doc.page_content[:100]}...")

if __name__ == "__main__":
    pdf_path = input("Enter the path to your PDF file: ")
    chunks = load_and_process_pdf(pdf_path)
    db = create_vector_store(chunks)
    print("\nPDF processed! You can now ask questions.")
    while True:
        question = input("\nAsk a question (or type 'quit' to exit): ")
        if question.lower() == "quit":
            break
        ask_question(db, question)