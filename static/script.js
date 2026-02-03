// Global state
let conversationHistory = [];
let lastUserMessage = '';
let isProcessing = false;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    checkHealth();
    loadDocuments();
});

function initializeApp() {
    // Auto-resize textarea
    const messageInput = document.getElementById('message-input');
    messageInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 200) + 'px';
    });
}

function setupEventListeners() {
    // Send button
    document.getElementById('send-btn').addEventListener('click', sendMessage);
    
    // Copy last question button
    document.getElementById('copy-last-btn').addEventListener('click', copyLastQuestion);
    
    // Endpoint radio buttons
    document.querySelectorAll('input[name="endpoint"]').forEach(radio => {
        radio.addEventListener('change', updateEndpointBadge);
    });
    
    // File upload
    document.getElementById('file-input').addEventListener('change', handleFileUpload);
    
    // Clear documents button
    document.getElementById('clear-docs-btn').addEventListener('click', clearDocuments);
}

function handleKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

async function sendMessage() {
    if (isProcessing) return;
    
    const messageInput = document.getElementById('message-input');
    const message = messageInput.value.trim();
    
    if (!message) return;
    
    // Save last user message
    lastUserMessage = message;
    document.getElementById('copy-last-btn').disabled = false;
    
    // Clear input
    messageInput.value = '';
    messageInput.style.height = 'auto';
    
    // Get settings
    const useRAG = document.getElementById('rag-toggle').checked;
    const endpointType = document.querySelector('input[name="endpoint"]:checked').value;
    
    // Add user message to chat
    addMessageToChat('user', message);
    
    // Show typing indicator
    showTypingIndicator();
    
    // Disable send button
    isProcessing = true;
    document.getElementById('send-btn').disabled = true;
    
    try {
        // Send request to backend
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: message,
                use_rag: useRAG,
                endpoint_type: endpointType,
                conversation_history: conversationHistory
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to get response');
        }
        
        const data = await response.json();
        
        // Update conversation history
        conversationHistory.push({
            role: 'user',
            content: message
        });
        conversationHistory.push({
            role: 'assistant',
            content: data.response
        });
        
        // Remove typing indicator
        hideTypingIndicator();
        
        // Add assistant message to chat
        addMessageToChat('assistant', data.response, data.sources);
        
    } catch (error) {
        hideTypingIndicator();
        addMessageToChat('assistant', `Error: ${error.message}`, null, true);
        console.error('Error:', error);
    } finally {
        isProcessing = false;
        document.getElementById('send-btn').disabled = false;
    }
}

function copyLastQuestion() {
    if (lastUserMessage) {
        document.getElementById('message-input').value = lastUserMessage;
        document.getElementById('message-input').focus();
    }
}

function addMessageToChat(role, content, sources = null, isError = false) {
    const chatContainer = document.getElementById('chat-container');
    
    // Remove welcome message if present
    const welcomeMessage = chatContainer.querySelector('.welcome-message');
    if (welcomeMessage) {
        welcomeMessage.remove();
    }
    
    // Create message element
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    // Create avatar
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? 'U' : 'AI';
    
    // Create content
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    if (isError) {
        contentDiv.style.color = '#dc3545';
    }
    
    // Format content with basic markdown support
    contentDiv.innerHTML = formatMessage(content);
    
    // Add sources if available
    if (sources && sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'message-sources';
        sourcesDiv.innerHTML = '<strong>Sources:</strong> ';
        sources.forEach(source => {
            const sourceTag = document.createElement('span');
            sourceTag.className = 'source-tag';
            sourceTag.textContent = source;
            sourcesDiv.appendChild(sourceTag);
        });
        contentDiv.appendChild(sourcesDiv);
    }
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);
    
    chatContainer.appendChild(messageDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function formatMessage(text) {
    // Basic markdown formatting
    let formatted = text;
    
    // Code blocks
    formatted = formatted.replace(/```(\w+)?\n([\s\S]*?)```/g, '<pre><code>$2</code></pre>');
    
    // Inline code
    formatted = formatted.replace(/`([^`]+)`/g, '<code>$1</code>');
    
    // Bold
    formatted = formatted.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    
    // Italic
    formatted = formatted.replace(/\*([^*]+)\*/g, '<em>$1</em>');
    
    // Line breaks
    formatted = formatted.replace(/\n/g, '<br>');
    
    return formatted;
}

function showTypingIndicator() {
    const chatContainer = document.getElementById('chat-container');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message assistant typing-indicator-message';
    typingDiv.innerHTML = `
        <div class="message-avatar">AI</div>
        <div class="message-content">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;
    chatContainer.appendChild(typingDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function hideTypingIndicator() {
    const typingIndicator = document.querySelector('.typing-indicator-message');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

function updateEndpointBadge() {
    const endpointType = document.querySelector('input[name="endpoint"]:checked').value;
    const badge = document.getElementById('endpoint-badge');
    badge.textContent = endpointType === 'ngc' ? 'NGC' : 'Local NIM';
}

async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        // Show upload status
        addMessageToChat('assistant', `Uploading and processing "${file.name}"...`);
        
        const response = await fetch('/api/upload-document', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to upload document');
        }
        
        const data = await response.json();
        addMessageToChat('assistant', `Document "${data.filename}" processed successfully! Added ${data.chunks_added} chunks to the knowledge base.`);
        
        // Reload documents list
        loadDocuments();
        
    } catch (error) {
        addMessageToChat('assistant', `Error uploading document: ${error.message}`, null, true);
        console.error('Upload error:', error);
    } finally {
        // Clear file input
        event.target.value = '';
    }
}

async function loadDocuments() {
    try {
        const response = await fetch('/api/documents');
        const data = await response.json();
        
        const documentsList = document.getElementById('documents-list');
        
        if (data.documents.length === 0) {
            documentsList.innerHTML = '<p class="loading-text">No documents uploaded yet</p>';
        } else {
            documentsList.innerHTML = '';
            data.documents.forEach(doc => {
                const docItem = document.createElement('div');
                docItem.className = 'document-item';
                
                const docName = document.createElement('div');
                docName.className = 'document-name';
                docName.textContent = doc.filename;
                
                const docSize = document.createElement('div');
                docSize.className = 'document-size';
                docSize.textContent = formatFileSize(doc.size);
                
                docItem.appendChild(docName);
                docItem.appendChild(docSize);
                documentsList.appendChild(docItem);
            });
        }
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

async function clearDocuments() {
    if (!confirm('Are you sure you want to clear all documents from the knowledge base?')) {
        return;
    }
    
    try {
        const response = await fetch('/api/clear-documents', {
            method: 'POST'
        });
        
        if (!response.ok) {
            throw new Error('Failed to clear documents');
        }
        
        addMessageToChat('assistant', 'All documents have been cleared from the knowledge base.');
        loadDocuments();
        
    } catch (error) {
        addMessageToChat('assistant', `Error clearing documents: ${error.message}`, null, true);
        console.error('Clear error:', error);
    }
}

async function checkHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        
        const statusDot = document.querySelector('.status-dot');
        const statusText = document.getElementById('status-text');
        
        if (data.status === 'healthy') {
            statusDot.classList.add('healthy');
            statusText.textContent = 'System Healthy';
        } else {
            statusText.textContent = 'System Issue';
        }
        
        // Show warnings for unconfigured endpoints
        if (!data.ngc_configured && !data.nim_configured) {
            addMessageToChat('assistant', 'Warning: No endpoints configured. Please set up NGC_API_KEY or NIM_BASE_URL in your .env file.', null, true);
        }
        
    } catch (error) {
        const statusText = document.getElementById('status-text');
        statusText.textContent = 'Connection Error';
        console.error('Health check error:', error);
    }
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Periodic health check
setInterval(checkHealth, 30000);
