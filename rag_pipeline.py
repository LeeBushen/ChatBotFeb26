"""
RAG Pipeline for document processing and retrieval
"""
import os
from typing import List, Dict
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
from dotenv import load_dotenv

load_dotenv()


class RAGPipeline:
    """RAG pipeline for document ingestion and retrieval"""
    
    def __init__(self):
        self.persist_directory = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
        self.embedding_model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(self.embedding_model_name)
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def is_initialized(self) -> bool:
        """Check if RAG pipeline is initialized"""
        return self.collection is not None
    
    def process_document(self, file_path: str, chunk_size: int = 500) -> int:
        """
        Process a document and add to vector store
        
        Args:
            file_path: Path to the document
            chunk_size: Size of text chunks
        
        Returns:
            Number of chunks added
        """
        # Extract text based on file type
        text = self._extract_text(file_path)
        
        # Split into chunks
        chunks = self._chunk_text(text, chunk_size)
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(chunks).tolist()
        
        # Generate IDs
        filename = os.path.basename(file_path)
        ids = [f"{filename}_{i}" for i in range(len(chunks))]
        
        # Add to collection
        self.collection.add(
            embeddings=embeddings,
            documents=chunks,
            ids=ids,
            metadatas=[{"source": filename, "chunk_id": i} for i in range(len(chunks))]
        )
        
        return len(chunks)
    
    def retrieve_context(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Retrieve relevant context for a query
        
        Args:
            query: User query
            top_k: Number of top results to return
        
        Returns:
            List of relevant document chunks with metadata
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])[0].tolist()
        
        # Query the collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        # Format results
        context_docs = []
        if results["documents"] and len(results["documents"][0]) > 0:
            for i in range(len(results["documents"][0])):
                context_docs.append({
                    "content": results["documents"][0][i],
                    "source": results["metadatas"][0][i]["source"],
                    "distance": results["distances"][0][i] if "distances" in results else None
                })
        
        return context_docs
    
    def clear_vector_store(self):
        """Clear all documents from the vector store"""
        # Delete and recreate collection
        self.client.delete_collection("documents")
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def _extract_text(self, file_path: str) -> str:
        """Extract text from a file"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == ".pdf":
            return self._extract_pdf_text(file_path)
        elif ext == ".txt":
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        else:
            # Try to read as text
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    return f.read()
            except:
                raise ValueError(f"Unsupported file type: {ext}")
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from a PDF file"""
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    
    def _chunk_text(self, text: str, chunk_size: int) -> List[str]:
        """
        Split text into chunks
        
        Args:
            text: Text to chunk
            chunk_size: Approximate size of each chunk
        
        Returns:
            List of text chunks
        """
        # Simple chunking by character count with overlap
        overlap = chunk_size // 4
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # Try to break at sentence boundary
            if end < len(text):
                last_period = chunk.rfind(".")
                last_newline = chunk.rfind("\n")
                break_point = max(last_period, last_newline)
                
                if break_point > chunk_size // 2:
                    chunk = chunk[:break_point + 1]
                    end = start + break_point + 1
            
            chunks.append(chunk.strip())
            start = end - overlap
        
        return [c for c in chunks if c]
