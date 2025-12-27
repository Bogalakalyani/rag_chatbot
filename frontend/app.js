// Configuration
const API_BASE_URL = 'http://localhost:8000';

// State
let collectionId = null;
let selectedFile = null;

// DOM Elements
const uploadArea = document.getElementById('upload-area');
const fileInput = document.getElementById('file-input');
const fileInfo = document.getElementById('file-info');
const fileName = document.getElementById('file-name');
const fileSize = document.getElementById('file-size');
const removeFileBtn = document.getElementById('remove-file');
const uploadBtn = document.getElementById('upload-btn');
const uploadProgress = document.getElementById('upload-progress');
const progressFill = document.getElementById('progress-fill');
const progressText = document.getElementById('progress-text');
const uploadSuccess = document.getElementById('upload-success');
const uploadError = document.getElementById('upload-error');
const errorMessage = document.getElementById('error-message');
const uploadSection = document.getElementById('upload-section');
const qaSection = document.getElementById('qa-section');
const chatMessages = document.getElementById('chat-messages');
const questionInput = document.getElementById('question-input');
const sendBtn = document.getElementById('send-btn');
const newDocumentBtn = document.getElementById('new-document-btn');

// Initialize
init();

function init() {
    setupEventListeners();
}

function setupEventListeners() {
    // Upload area click
    uploadArea.addEventListener('click', () => fileInput.click());
    
    // File input change
    fileInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // Remove file
    removeFileBtn.addEventListener('click', clearFile);
    
    // Upload button
    uploadBtn.addEventListener('click', uploadDocument);
    
    // Question input
    questionInput.addEventListener('input', handleQuestionInput);
    questionInput.addEventListener('keypress', handleKeyPress);
    
    // Send button
    sendBtn.addEventListener('click', sendQuestion);
    
    // New document button
    newDocumentBtn.addEventListener('click', resetApp);
}

// File Selection
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        validateAndSetFile(file);
    }
}

function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    
    const file = e.dataTransfer.files[0];
    if (file) {
        validateAndSetFile(file);
    }
}

function validateAndSetFile(file) {
    // Validate file type
    const allowedTypes = ['.pdf', '.docx', '.txt'];
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
    
    if (!allowedTypes.includes(fileExtension)) {
        showError('Invalid file type. Please upload PDF, DOCX, or TXT files.');
        return;
    }
    
    // Validate file size (50MB)
    const maxSize = 50 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('File too large. Maximum size is 50MB.');
        return;
    }
    
    selectedFile = file;
    displayFileInfo(file);
    uploadBtn.disabled = false;
    hideError();
}

function displayFileInfo(file) {
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    uploadArea.classList.add('hidden');
    fileInfo.classList.remove('hidden');
}

function clearFile() {
    selectedFile = null;
    fileInput.value = '';
    uploadArea.classList.remove('hidden');
    fileInfo.classList.add('hidden');
    uploadBtn.disabled = true;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Upload Document
async function uploadDocument() {
    if (!selectedFile) return;
    
    uploadBtn.disabled = true;
    hideError();
    hideSuccess();
    showProgress('Uploading document...');
    
    const formData = new FormData();
    formData.append('file', selectedFile);
    
    try {
        const response = await fetch(`${API_BASE_URL}/ingest`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }
        
        const data = await response.json();
        collectionId = data.collection_id;
        
        updateProgress(100, 'Processing document...');
        
        // Simulate processing time
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        hideProgress();
        showSuccess();
        
        // Show QA section after 1 second
        setTimeout(() => {
            uploadSection.classList.add('hidden');
            qaSection.classList.remove('hidden');
            questionInput.focus();
        }, 1000);
        
    } catch (error) {
        console.error('Upload error:', error);
        hideProgress();
        showError(error.message);
        uploadBtn.disabled = false;
    }
}

// Question Input
function handleQuestionInput() {
    const question = questionInput.value.trim();
    sendBtn.disabled = question.length === 0;
    
    // Auto-resize textarea
    questionInput.style.height = 'auto';
    questionInput.style.height = questionInput.scrollHeight + 'px';
}

function handleKeyPress(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        if (!sendBtn.disabled) {
            sendQuestion();
        }
    }
}

// Send Question
async function sendQuestion() {
    const question = questionInput.value.trim();
    if (!question || !collectionId) return;
    
    // Add user message
    addMessage(question, 'user');
    
    // Clear input
    questionInput.value = '';
    questionInput.style.height = 'auto';
    sendBtn.disabled = true;
    
    // Show loading
    const loadingId = addLoadingMessage();
    
    try {
        const response = await fetch(`${API_BASE_URL}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                collection_id: collectionId,
                question: question
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Query failed');
        }
        
        const data = await response.json();
        
        // Remove loading message
        removeLoadingMessage(loadingId);
        
        // Add assistant message
        addMessage(data.answer, 'assistant');
        
    } catch (error) {
        console.error('Query error:', error);
        removeLoadingMessage(loadingId);
        addMessage('Sorry, I encountered an error processing your question. Please try again.', 'assistant');
    }
}

// Chat Messages
function addMessage(text, type) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message message-${type}`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = text;
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addLoadingMessage() {
    const loadingId = 'loading-' + Date.now();
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message message-loading';
    messageDiv.id = loadingId;
    
    messageDiv.innerHTML = `
        <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
        </div>
        <span>Thinking...</span>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return loadingId;
}

function removeLoadingMessage(loadingId) {
    const loadingMsg = document.getElementById(loadingId);
    if (loadingMsg) {
        loadingMsg.remove();
    }
}

// Progress
function showProgress(text) {
    progressText.textContent = text;
    uploadProgress.classList.remove('hidden');
    updateProgress(0);
}

function updateProgress(percent, text) {
    progressFill.style.width = percent + '%';
    if (text) {
        progressText.textContent = text;
    }
}

function hideProgress() {
    uploadProgress.classList.add('hidden');
}

// Alerts
function showSuccess() {
    uploadSuccess.classList.remove('hidden');
}

function hideSuccess() {
    uploadSuccess.classList.add('hidden');
}

function showError(message) {
    errorMessage.textContent = message;
    uploadError.classList.remove('hidden');
}

function hideError() {
    uploadError.classList.add('hidden');
}

// Reset App
function resetApp() {
    collectionId = null;
    selectedFile = null;
    fileInput.value = '';
    
    // Clear messages
    chatMessages.innerHTML = `
        <div class="welcome-message">
            <p>👋 Your document is ready! Ask me anything about it.</p>
        </div>
    `;
    
    // Reset UI
    uploadSection.classList.remove('hidden');
    qaSection.classList.add('hidden');
    clearFile();
    hideProgress();
    hideSuccess();
    hideError();
}
