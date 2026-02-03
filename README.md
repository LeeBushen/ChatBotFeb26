# LLM Chatbot with RAG

A modern web-based chatbot interface that supports NVIDIA NGC and local NIM endpoints with optional RAG (Retrieval-Augmented Generation) capabilities.

## Features

- **Dual Endpoint Support**: Switch between NVIDIA NGC cloud API and local NIM inference
- **RAG Pipeline**: Upload documents (PDF, TXT) for context-aware responses
- **Toggle RAG**: Enable/disable RAG to compare responses with and without document context
- **Copy Last Question**: Easily resend your previous question
- **Modern UI**: Clean, dark-themed interface with real-time status indicators
- **Document Management**: Upload, view, and clear documents from the knowledge base

## Architecture

- **Backend**: FastAPI (Python) with async support
- **Frontend**: Vanilla JavaScript with modern CSS
- **Vector Database**: ChromaDB for document embeddings
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **LLM Integration**: OpenAI-compatible API for both NGC and NIM

## Prerequisites

- Python 3.8+
- NVIDIA NGC API key (for NGC endpoint) - Get it from https://org.ngc.nvidia.com/setup/api-key
- Local NIM instance (for local endpoint) - Optional

## Installation

1. **Clone or navigate to the project directory**:
```bash
cd c:\Users\lbushen\Cursor\Chatbot
```

2. **Create a virtual environment** (recommended):
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**:
   - Copy `.env.example` to `.env`
   - Edit `.env` and add your configuration:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

5. **Edit the .env file** with your settings:
```env
# NVIDIA NGC API Key (required for NGC endpoint)
NGC_API_KEY=nvapi-your-actual-api-key-here

# NGC Configuration
NGC_BASE_URL=https://integrate.api.nvidia.com/v1
NGC_MODEL_NAME=meta/llama3-70b-instruct

# Local NIM Configuration (required for local endpoint)
NIM_BASE_URL=http://localhost:8000/v1
NIM_MODEL_NAME=meta/llama3-8b-instruct

# Vector Database
CHROMA_PERSIST_DIRECTORY=./chroma_db

# Embedding Model
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Documents Directory
DOCUMENTS_DIR=./documents
```

## Usage

### Starting the Server

Run the FastAPI server:

```bash
python app.py
```

The server will start on `http://localhost:8080`

### Accessing the Interface

Open your web browser and navigate to:
```
http://localhost:8080
```

### Using the Chatbot

1. **Select Endpoint**: Choose between NVIDIA NGC or Local NIM in the sidebar
2. **Upload Documents** (Optional): Click "Upload Document" to add PDFs or text files to the knowledge base
3. **Enable/Disable RAG**: Toggle the RAG switch to use or bypass document context
4. **Ask Questions**: Type your question in the input box and press Enter or click Send
5. **Copy Last Question**: Click the copy icon to resend your previous question

### Keyboard Shortcuts

- `Enter`: Send message
- `Shift + Enter`: New line in message input

## API Endpoints

### Chat
```
POST /api/chat
```
Send a message and get a response.

**Request Body**:
```json
{
  "message": "What is machine learning?",
  "use_rag": true,
  "endpoint_type": "ngc",
  "conversation_history": []
}
```

**Response**:
```json
{
  "response": "Machine learning is...",
  "sources": ["document1.pdf", "document2.txt"],
  "endpoint_used": "ngc"
}
```

### Upload Document
```
POST /api/upload-document
```
Upload a document for RAG.

**Form Data**: `file` (PDF or TXT)

### List Documents
```
GET /api/documents
```
Get list of uploaded documents.

### Clear Documents
```
POST /api/clear-documents
```
Remove all documents from vector store.

### Health Check
```
GET /api/health
```
Check system status and configuration.

## Setting Up Local NIM

To use local NIM inference:

1. **Install NVIDIA NIM** following the official documentation
2. **Start NIM service** on port 8000 (or configure a different port in `.env`)
3. **Ensure the model is loaded** and accessible via the API
4. **Update NIM_BASE_URL and NIM_MODEL_NAME** in your `.env` file

Example NIM setup:
```bash
# This is a placeholder - refer to NVIDIA NIM documentation for actual setup
docker run -d --gpus all -p 8000:8000 nvcr.io/nim/meta/llama3-8b-instruct:latest
```

See `NVIDIA_SETUP.md` for detailed instructions.

## Troubleshooting

### "NGC_API_KEY not configured"
- Make sure you've created a `.env` file from `.env.example`
- Add your NGC API key from https://org.ngc.nvidia.com/setup/api-key

### Connection errors to NIM
- Verify NIM is running: `curl http://localhost:8000/v1/models`
- Check the port and URL in `.env` match your NIM configuration
- Ensure no firewall is blocking the connection

### Documents not being retrieved
- Check that RAG is enabled (toggle switch)
- Verify documents were uploaded successfully
- Ensure the `chroma_db` directory exists and is writable

### Slow responses
- NGC responses depend on internet connection and API load
- Local NIM performance depends on your GPU and model size
- Consider using smaller models for faster inference

### NumPy compatibility errors
- The requirements.txt includes `numpy<2.0.0` to ensure compatibility with ChromaDB
- If you encounter NumPy errors, run: `pip install "numpy<2.0.0" --force-reinstall`

## Project Structure

```
Chatbot/
├── app.py                  # Main FastAPI application
├── llm_client.py          # LLM endpoint client (NGC/NIM)
├── rag_pipeline.py        # RAG document processing
├── requirements.txt       # Python dependencies
├── .env                   # Configuration (create from .env.example)
├── .env.example          # Example configuration
├── README.md             # This file
├── QUICKSTART.md         # Quick start guide
├── NVIDIA_SETUP.md       # NGC/NIM configuration
├── test_setup.py         # Setup verification script
├── start.bat             # Windows start script
├── start.sh              # Linux/Mac start script
├── static/               # Frontend files
│   ├── index.html       # Main HTML page
│   ├── styles.css       # Styling
│   └── script.js        # JavaScript logic
├── documents/           # Uploaded documents (auto-created)
└── chroma_db/          # Vector database (auto-created)
```

## Development

### Running in Development Mode

For auto-reload on code changes:

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8080
```

### Adding New Features

- **Backend**: Modify `app.py`, `llm_client.py`, or `rag_pipeline.py`
- **Frontend**: Edit files in the `static/` directory
- **Styling**: Update `static/styles.css`
- **Functionality**: Modify `static/script.js`

## Security Notes

- Keep your `.env` file secure and never commit it to version control
- The NGC API key provides access to your NVIDIA account
- Consider implementing rate limiting for production use
- Add authentication if deploying publicly

## Testing Your Setup

Run the test script to verify everything is configured correctly:

```bash
python test_setup.py
```

This checks:
- Python version
- Installed dependencies
- Environment configuration
- Required directories
- All necessary files

## License

This project is provided as-is for educational and development purposes.

## Support

For issues related to:
- **NVIDIA NGC**: Visit https://docs.nvidia.com/ngc/
- **NVIDIA NIM**: Check NVIDIA NIM documentation
- **This Application**: Review the code and logs for debugging

## Acknowledgments

- Built with FastAPI, ChromaDB, and Sentence Transformers
- Designed for NVIDIA NGC and NIM integration
- Inspired by modern chatbot interfaces
