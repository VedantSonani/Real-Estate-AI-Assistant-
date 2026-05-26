from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PDFPlumberLoader
import os
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

from App.app import App
from Graph.state import State

def chunk_pdf(documents):
    """
    Chunks a document into smaller pieces.

    Args:
        document (Document obj): The document to be chunked.
        chunk_size (int): The size of each chunk in characters.
        chunk_overlap (int): The number of characters to overlap between chunks.

    Returns:
        list: A list of chunks.
    """
    
    chunk_size=700
    chunk_overlap=140

    chunks = []
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    
    for document in documents:
        if document.metadata.get("page") == 0:
            continue
        
        source_path = document.metadata.get("file_path")
        file_title = os.path.splitext(os.path.basename(source_path))[0]
        text = text_splitter.split_documents([document])

        # add custom metadata to each chunk to indicate which file it came from
        for chunk in text:
            chunk.metadata["chunk_focus"] = file_title

        chunks.extend(text)
    
    return chunks

def embed_pdf(pdf_path):
    """pdf loading and chunking"""
    loader = PDFPlumberLoader(pdf_path)
    documents = loader.lazy_load()
    chunks = chunk_pdf(documents)
    print(f"Number of chunks: {len(chunks)} of file {chunks[0].metadata.get('source', 'Unknown_Source')}")
    
    App.vector_store.add_documents(chunks)

def document_embedding_node(state: State):
    knowledge_pdf_list = ["knowledge_v2/01_company_overvie.pdf",
                           "knowledge_v2/02_buyers guide.pdf",
                           "knowledge_v2/03_sellers_guide.pdf",
                           "knowledge_v2/04_neighbourhood profiles.pdf",
                           "knowledge_v2/05_home_loan_guide.pdf"]
        
    for pdf in knowledge_pdf_list:
        print(f"Processing {pdf}...")
        embed_pdf(pdf)
    print("Documents embedded successfully.")
    
    return 
