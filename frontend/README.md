# Document QA System - Frontend

Simple, clean frontend for the Document QA RAG application.

## Features

- 📤 **File Upload** - Drag & drop or click to upload PDF, DOCX, or TXT files
- 💬 **Chat Interface** - Ask questions about your uploaded document
- ⚡ **Real-time Responses** - Get instant answers from your documents
- 🎨 **Modern UI** - Clean, responsive design
- 📱 **Mobile Friendly** - Works on all devices

## Setup

### Option 1: Simple HTTP Server (Python)

```bash
cd assignment/frontend
python -m http.server 8080
```

Then open: http://localhost:8080

### Option 2: Simple HTTP Server (Node.js)

```bash
cd assignment/frontend
npx http-server -p 8080
```

Then open: http://localhost:8080

### Option 3: VS Code Live Server

1. Install "Live Server" extension in VS Code
2. Right-click on `index.html`
3. Select "Open with Live Server"

## Configuration

The frontend connects to the backend API at `http://localhost:8000` by default.

To change the API URL, edit `app.js`:

```javascript
const API_BASE_URL = 'http://localhost:8000';  // Change this
```

## Usage

### Step 1: Upload Document

1. Click the upload area or drag & drop a file
2. Supported formats: PDF, DOCX, TXT
3. Maximum file size: 50MB
4. Click "Upload Document"
5. Wait for processing to complete

### Step 2: Ask Questions

1. Type your question in the chat input
2. Press Enter or click the send button
3. Wait for the AI to respond
4. Continue asking questions about the document

### Features:

- **Multi-line input**: Press Shift+Enter for new line
- **Auto-resize**: Input box grows with your text
- **Loading indicator**: See when AI is thinking
- **Chat history**: Scroll through previous Q&A
- **New document**: Upload a different document anytime

## File Structure

```
frontend/
├── index.html      # Main HTML structure
├── styles.css      # All styling
├── app.js          # Application logic
└── README.md       # This file
```

## API Endpoints Used

### 1. Upload Document
```
POST /ingest
Content-Type: multipart/form-data

Body: file (PDF/DOCX/TXT)

Response:
{
    "collection_id": "doc_abc123...",
    "filename": "document.pdf",
    "content_type": "application/pdf",
    "message": "Document ingested successfully"
}
```

### 2. Ask Question
```
POST /query
Content-Type: application/json

Body:
{
    "collection_id": "doc_abc123...",
    "question": "What is the main topic?"
}

Response:
{
    "collection_id": "doc_abc123...",
    "question": "What is the main topic?",
    "answer": "The main topic is..."
}
```

## Browser Support

- ✅ Chrome (recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Edge
- ✅ Mobile browsers

## Troubleshooting

### CORS Error

If you see CORS errors in the browser console, you need to enable CORS in the backend.

Add to `backend/app/main.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Backend Not Running

Make sure the backend is running on `http://localhost:8000`:

```bash
cd assignment/backend
uvicorn app.main:app --reload
```

### File Upload Fails

Check:
1. File size is under 50MB
2. File format is PDF, DOCX, or TXT
3. Backend is running and accessible
4. Check browser console for errors

## Customization

### Change Colors

Edit `styles.css`:

```css
/* Primary gradient */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

/* Change to your colors */
background: linear-gradient(135deg, #your-color-1 0%, #your-color-2 100%);
```

### Change Max File Size

Edit `app.js`:

```javascript
// Current: 50MB
const maxSize = 50 * 1024 * 1024;

// Change to 100MB
const maxSize = 100 * 1024 * 1024;
```

### Add File Types

Edit `app.js`:

```javascript
const allowedTypes = ['.pdf', '.docx', '.txt'];

// Add more types
const allowedTypes = ['.pdf', '.docx', '.txt', '.md', '.csv'];
```

## Screenshots

### Upload Screen
- Clean upload area with drag & drop
- File validation and preview
- Progress indicator

### Chat Screen
- Chat-style interface
- User messages on right (purple)
- AI responses on left (white)
- Typing indicator while processing

## Performance

- **Initial Load**: < 1 second
- **File Upload**: Depends on file size and network
- **Question Response**: 2-3 seconds (first time), < 50ms (cached)

## Security Notes

- Files are uploaded to backend, not stored in browser
- No sensitive data stored in localStorage
- Collection IDs are temporary and session-based
- Always use HTTPS in production

## Future Enhancements

Possible improvements:
- [ ] File upload progress percentage
- [ ] Multiple document support
- [ ] Export chat history
- [ ] Dark mode
- [ ] Voice input
- [ ] PDF preview
- [ ] Suggested questions
- [ ] Share conversation link

## License

Same as the backend application.
