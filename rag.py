
from uuid import uuid4
from dotenv import load_dotenv
from pathlib import Path

from langchain_groq import ChatGroq
from langchain_community.document_loaders import UnstructuredURLLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface.embeddings import HuggingFaceEmbeddings


load_dotenv()


# Constants
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

VECTORSTORE_DIR = Path(__file__).parent / "resources" / "vectorstore_fresh"

COLLECTION_NAME = "real_estate"


# Global components
llm = None
vector_store = None


def initialize_components():
    global llm, vector_store

    # Initialize Groq LLM
    if llm is None:
        llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0.3,
            max_tokens=500
        )

    # Initialize ChromaDB
    if vector_store is None:
        embedding_function = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"trust_remote_code": True}
        )

        vector_store = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embedding_function,
            persist_directory=str(VECTORSTORE_DIR)
        )


def process_urls(urls):
    # Initialize components
    yield "Initializing components..."

    initialize_components()

    # Reset existing collection
    yield "Resetting vector store..."

    vector_store.reset_collection()

    # Load website content
    yield "Loading website data..."

    loader = UnstructuredURLLoader(urls=urls)
    documents = loader.load()

    if not documents:
        raise ValueError("No content could be extracted from the provided URLs.")

    # Split documents into chunks
    yield "Splitting text into chunks..."

    text_splitter = RecursiveCharacterTextSplitter(
        separators=["\n\n", "\n", ".", " "],
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = text_splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No text chunks were generated from the website data.")

    # Add chunks to ChromaDB
    yield "Adding chunks to vector database..."

    uuids = [str(uuid4()) for _ in range(len(chunks))]

    vector_store.add_documents(
        documents=chunks,
        ids=uuids
    )

    yield "Successfully added documents to vector database!"


def generate_answer(query):
    # Ensure components are initialized
    initialize_components()

    # Retrieve relevant documents
    retriever = vector_store.as_retriever(
        search_kwargs={"k": 4}
    )

    docs = retriever.invoke(query)

    if not docs:
        return "No relevant information found.", ""

    # Prepare context
    context = "\n\n".join(
        doc.page_content for doc in docs
    )

    # Generate answer using Groq
    response = llm.invoke(
        f"""
Answer the question using only the information below.

Give a short, direct answer. If the information is not available,
clearly say that the provided documents do not contain the answer.

Information:
{context}

Question: {query}

Answer:
"""
    )

    # Extract source URLs
    sources = ", ".join(
        dict.fromkeys(
            doc.metadata.get("source", "")
            for doc in docs
            if doc.metadata.get("source")
        )
    )

    return response.content, sources
