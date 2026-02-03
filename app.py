"""
Main FastAPI application for Lee Bushen's RAG chatbot
"""
import os
from typing import Optional, List
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import httpx
from rag_pipeline import RAGPipeline
from llm_client import LLMClient

# Load environment variables
load_dotenv()

app = FastAPI(title="Lee Bushen's RAG chatbot", version="1.0.0")

# Initialize RAG pipeline
rag_pipeline = RAGPipeline()

# Initialize LLM client
llm_client = LLMClient()


class ChatRequest(BaseModel):
    message: str
    use_rag: bool = True
    endpoint_type: str = "ngc"  # "ngc" or "nim"
    conversation_history: Optional[List[dict]] = None


class ChatResponse(BaseModel):
    response: str
    sources: Optional[List[str]] = None
    endpoint_used: str


class DocumentUploadResponse(BaseModel):
    message: str
    filename: str
    chunks_added: int


@app.get("/")
async def read_root():
    """Serve the main HTML page"""
    return FileResponse("static/index.html")


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint that handles both RAG and direct queries
    """
    try:
        # If RAG is enabled, retrieve relevant context
        context = None
        sources = None
        
        if request.use_rag:
            context_docs = rag_pipeline.retrieve_context(request.message, top_k=3)
            if context_docs:
                context = "\n\n".join([doc["content"] for doc in context_docs])
                sources = [doc["source"] for doc in context_docs]
        
        # Build the prompt
        if context:
            system_message = """You are a helpful AI assistant. Use the following context to answer the user's question. 
If the context doesn't contain relevant information, say so and provide a general answer based on your knowledge.

Context:
{context}

Please answer the question based on the context provided above.""".format(context=context)
        else:
            system_message = "You are a helpful AI assistant. Please answer the user's question."
        
        # Get response from LLM
        response = await llm_client.get_completion(
            message=request.message,
            system_message=system_message,
            endpoint_type=request.endpoint_type,
            conversation_history=request.conversation_history or []
        )
        
        return ChatResponse(
            response=response,
            sources=sources,
            endpoint_used=request.endpoint_type
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/upload-document", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a document for RAG
    """
    try:
        # Save the uploaded file
        documents_dir = os.getenv("DOCUMENTS_DIR", "./documents")
        os.makedirs(documents_dir, exist_ok=True)
        
        file_path = os.path.join(documents_dir, file.filename)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Process the document and add to vector store
        chunks_added = rag_pipeline.process_document(file_path)
        
        return DocumentUploadResponse(
            message="Document processed successfully",
            filename=file.filename,
            chunks_added=chunks_added
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/documents")
async def list_documents():
    """
    List all uploaded documents
    """
    try:
        documents_dir = os.getenv("DOCUMENTS_DIR", "./documents")
        if not os.path.exists(documents_dir):
            return {"documents": []}
        
        documents = []
        for filename in os.listdir(documents_dir):
            file_path = os.path.join(documents_dir, filename)
            if os.path.isfile(file_path):
                documents.append({
                    "filename": filename,
                    "size": os.path.getsize(file_path)
                })
        
        return {"documents": documents}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/clear-documents")
async def clear_documents():
    """
    Clear all documents from the vector store
    """
    try:
        rag_pipeline.clear_vector_store()
        return {"message": "All documents cleared from vector store"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "rag_enabled": rag_pipeline.is_initialized(),
        "ngc_configured": bool(os.getenv("NGC_API_KEY")),
        "nim_configured": bool(os.getenv("NIM_BASE_URL"))
    }


# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
