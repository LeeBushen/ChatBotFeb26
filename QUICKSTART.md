# Quick Start Guide

Get up and running in 5 minutes!

## Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Note**: If you encounter NumPy compatibility errors, the requirements.txt already includes the fix (`numpy<2.0.0`).

## Step 2: Configure Environment

1. Copy the example environment file:
```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

2. Edit `.env` and add your NGC API key:
```env
NGC_API_KEY=nvapi-your-actual-api-key-here
```

Get your API key from: https://org.ngc.nvidia.com/setup/api-key

## Step 3: Start the Server

### Option A: Using the start script (Windows)
```bash
start.bat
```

### Option B: Using the start script (Linux/Mac)
```bash
chmod +x start.sh
./start.sh
```

### Option C: Direct Python
```bash
python app.py
```

## Step 4: Open Your Browser

Navigate to: http://localhost:8080

## First Steps

1. **Test the Connection**: The status indicator in the sidebar should show "System Healthy"

2. **Ask a Question**: Type a simple question like "What is machine learning?" and press Enter

3. **Upload a Document**: 
   - Click "Upload Document" in the sidebar
   - Select a PDF or TXT file
   - Wait for processing confirmation

4. **Ask About Your Document**: 
   - Make sure RAG is enabled (toggle should be on)
   - Ask a question related to your uploaded document

5. **Compare Responses**:
   - Ask a question with RAG enabled
   - Toggle RAG off
   - Click the copy icon to resend the same question
   - See how the response differs

## Troubleshooting

### Port Already in Use
If port 8080 is already in use, modify the port in `app.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8081)  # Change 8080 to 8081
```

### NGC API Key Error
- Verify your API key is correct in `.env`
- Ensure there are no extra spaces or quotes around the key
- Check your NGC account is active

### Local NIM Not Working
- This is optional - you can use NGC without NIM
- To use NIM, ensure it's running on the configured port
- Update `NIM_BASE_URL` in `.env` to match your NIM setup

### NumPy Compatibility Error
If you see `AttributeError: 'np.float_' was removed`:
```bash
pip uninstall -y numpy
pip install "numpy<2.0.0"
```

### Server Won't Start - Missing .env File
- Make sure you created the `.env` file from `.env.example`
- The `.env` file must exist even if you haven't added your API key yet

## What's Next?

- Read the full [README.md](README.md) for detailed documentation
- Explore the API endpoints
- Customize the UI in `static/` directory
- Add more document types by extending `rag_pipeline.py`
- Check [NVIDIA_SETUP.md](NVIDIA_SETUP.md) for NGC and NIM configuration

## Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Start server
python app.py

# Start with auto-reload (development)
uvicorn app:app --reload --host 0.0.0.0 --port 8080

# Check if server is running
curl http://localhost:8080/api/health

# Test setup
python test_setup.py
```

## Using the Interface

### Sidebar Controls

- **Endpoint Selection**: Choose between NVIDIA NGC (cloud) or Local NIM
- **RAG Toggle**: Enable/disable document context for responses
- **Upload Document**: Add PDF or TXT files to knowledge base
- **Documents List**: View all uploaded documents
- **Clear All Documents**: Remove all documents from vector store
- **Status Indicator**: Shows system health (green = healthy)

### Chat Features

- **Message Input**: Type your question (supports multi-line with Shift+Enter)
- **Copy Last Question**: Click 📋 icon to resend previous question
- **Send Button**: Click or press Enter to send message
- **Message History**: Scrollable conversation history
- **Sources**: When RAG is enabled, see which documents were used

### Testing RAG

1. Upload a document about a specific topic
2. Enable RAG (toggle ON)
3. Ask a question about the document content
4. Notice the "Sources" section showing which documents were used
5. Toggle RAG OFF
6. Use the copy icon to ask the same question
7. Compare how the answer changes without document context

## Example Usage

### Example 1: General Knowledge (No RAG)

1. Toggle RAG OFF
2. Ask: "What is the capital of France?"
3. Get response from LLM's training data

### Example 2: Document-Based (With RAG)

1. Upload a PDF about your company policies
2. Toggle RAG ON
3. Ask: "What is the vacation policy?"
4. Get response based on your uploaded document
5. See the document name in "Sources"

### Example 3: Comparing Responses

1. Toggle RAG ON
2. Ask: "What are the main features?"
3. Note the response
4. Toggle RAG OFF
5. Click the copy icon (📋)
6. Compare the two responses

## Need Help?

Check these files:
- `README.md` - Complete documentation
- `NVIDIA_SETUP.md` - NGC/NIM configuration
- `test_setup.py` - Verify your installation

Or check the terminal output for error messages when the server is running.

## Tips

- **Start Simple**: Test with NGC first before setting up local NIM
- **Upload Relevant Documents**: RAG works best with documents related to your questions
- **Experiment**: Toggle RAG on/off to see the difference in responses
- **Check Sources**: When RAG is enabled, verify which documents were used
- **Monitor Status**: Green indicator means everything is working

## Success!

If you see the chat interface at http://localhost:8080 and can send messages, you're all set! Enjoy your chatbot with RAG capabilities.
