import os
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from qdrant_client_helper import get_vector_store, COLLECTION_NAME

load_dotenv()

def ingest_codebase(target_dir: str):
    print(f"Loading documents from {target_dir}...")
    # Load basic application files
    loader = DirectoryLoader(
        target_dir, 
        glob="**/*.py",
        use_multithreading=True
    )
    docs = loader.load()
    
    js_loader = DirectoryLoader(
        target_dir,
        glob="**/*.jsx",
        use_multithreading=True
    )
    docs.extend(js_loader.load())

    if not docs:
        print("No documents found!")
        return

    print(f"Found {len(docs)} files. Splitting text...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    
    print(f"Adding {len(splits)} chunks to Qdrant...")
    vector_store = get_vector_store()
    if not vector_store:
        print("Error: OPENAI_API_KEY must be set in .env to create embeddings.")
        return
        
    vector_store.add_documents(splits)
    print("Ingestion complete. The Voice Agent now has codebase context!")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    ingest_codebase(parent_dir)
