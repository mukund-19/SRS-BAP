# SRS Document Generator

A full-stack Python pipeline application that processes uploaded documents (PDF/DOCX/TXT) and converts them into structured SRS (Software Requirements Specification) DOCX files using the Gemini 3.1 Flash Lite Preview API.

## Features

- Upload PDF, DOCX, or TXT files
- Automatic text extraction and chunking (500 words max per chunk)
- Rate-limited API processing (15 requests per minute)
- Real-time progress tracking with Server-Sent Events
- Structured output generation following CAF red template format
- Final DOCX file with 12-column tabular format
- Clean, modern web interface
- Model: **gemini-3.1-flash-lite-preview**

## Architecture

```
/
├── backend/
│   ├── main.py                    # FastAPI application
│   ├── config.py                  # Configuration management
│   ├── services/                  # Core business logic
│   │   ├── text_extractor.py     # Extract text from files
│   │   ├── chunker.py             # Split text into chunks
│   │   ├── rate_limiter.py       # API rate limiting
│   │   ├── gemini_client.py      # Gemini API integration
│   │   ├── merger.py              # Merge structured outputs
│   │   └── docx_generator.py     # Generate DOCX tables
│   ├── models/                    # Pydantic models
│   │   └── schemas.py
│   ├── utils/                     # Utility functions
│   │   └── file_utils.py
│   └── requirements.txt           # Python dependencies
├── frontend/                      # Web UI
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── uploads/                       # Runtime storage
├── logs/                          # Application logs
├── .env                           # Environment variables
└── .gitignore
```

## Installation

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

### Setup

1. **Clone or navigate to the project directory**

```bash
cd "e:\Bap Project"
```

2. **Install Python dependencies**

```bash
cd backend
pip install -r requirements.txt
```

3. **Verify environment configuration**

The `.env` file has already been created with your API key. If you need to change it, edit:

```
GEMINI_API_KEY=your_api_key_here
```

4. **Create logs directory** (if not exists)

```bash
mkdir -p ../logs
```

## Running the Application

### Start the Backend Server

From the `backend` directory:

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend will start on `http://localhost:8000`

### Access the Frontend

Open your web browser and navigate to:

```
http://localhost:8000
```

## Usage

1. **Upload a Document**
   - Click the file input or drag and drop a PDF, DOCX, or TXT file
   - Click "Upload and Process"

2. **Monitor Progress**
   - Real-time progress bar shows processing status
   - See current chunk being processed
   - Rate limiting automatically enforced (60s wait after 15 chunks)

3. **Download Results**
   - When complete, click "Download DOCX"
   - The generated SRS document will download automatically

## API Endpoints

### POST `/upload`
- **Description**: Upload a document for processing
- **Request**: Multipart form data with file
- **Response**: JSON with file_id
- **Accepted Formats**: PDF, DOCX, TXT

### GET `/progress/{file_id}`
- **Description**: Server-Sent Events stream for real-time progress
- **Response**: Event stream with processing updates

### GET `/download/{file_id}`
- **Description**: Download the generated DOCX file
- **Response**: DOCX file

## Rate Limiting

The application enforces strict rate limiting to comply with API constraints:

- **RPM (Requests Per Minute)**: 15 requests max
- **Strategy**: Sliding window rate limiter
- **Behavior**: Automatically waits 60 seconds after 15 requests

When rate limit is reached, the application will:
- Wait for the required time
- Update the progress indicator
- Resume processing automatically

## Output Format

The generated DOCX contains a table with 12 columns:

1. **Field Number** - Unique field identifier
2. **Name** - Field name
3. **Type** - Input type (text, select, date, etc.)
4. **Mandatory** - Yes/No/Conditional/Auto Populated/Auto Calculated
5. **Grid** - 6 or 12 (column span)
6. **Validation** - Validation rules and patterns
7. **Default** - Default value
8. **Readonly** - Yes/No
9. **Source** - Data source (MASTER/STATIC/NA)
10. **Options** - Available options for select/radio fields
11. **Condition** - Conditional logic
12. **Help Text** - User guidance

## Transformation Prompt

The application uses a specialized transformation prompt that:
- Preserves all field information exactly
- Normalizes messy input text
- Uses strict structured output format
- Ensures outputs are mergeable
- Follows CAF red template specifications

## Error Handling

- **Upload Errors**: Invalid file types rejected
- **Processing Errors**: Automatic retry (max 2 retries per chunk)
- **API Errors**: Exponential backoff retry strategy
- **Network Errors**: User-friendly error messages

## Logging

Application logs are stored in `logs/app.log` with:
- Timestamp
- Log level (INFO, WARNING, ERROR)
- Module name
- Message details

## File Storage

Uploaded files are organized by unique file ID:

```
uploads/
└── <file_id>/
    ├── original.pdf (or .docx, .txt)
    ├── chunks/
    │   ├── chunk_1.txt
    │   ├── chunk_2.txt
    │   └── ...
    ├── outputs/
    │   ├── output_1.txt
    │   ├── output_2.txt
    │   └── ...
    └── final_output.docx
```

## Security Considerations

- API key stored in `.env` (never committed to version control)
- File type validation on upload
- UUID-based file IDs prevent path traversal
- CORS enabled for frontend communication

## Troubleshooting

### Port Already in Use
If port 8000 is already in use:

```bash
uvicorn main:app --port 8001
```

### API Key Issues
Verify your `.env` file contains:

```
GEMINI_API_KEY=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
```

### Import Errors
Ensure all dependencies are installed:

```bash
pip install -r requirements.txt
```

### File Upload Fails
Check file size (max 50MB recommended) and format (PDF/DOCX/TXT only)

## Development

### Project Structure

- **Backend**: FastAPI with async support
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **API Client**: Google Generative AI SDK (google-generativeai)
- **Rate Limiting**: Custom sliding window implementation
- **Text Processing**: pdfplumber, python-docx
- **DOCX Generation**: python-docx with table formatting

### Adding Features

To extend functionality:
1. Add new service in `backend/services/`
2. Update API endpoints in `backend/main.py`
3. Modify frontend in `frontend/` files as needed

## License

This project is provided as-is for document processing automation.

## Support

For issues or questions:
1. Check the logs in `logs/app.log`
2. Verify API key configuration
3. Ensure all dependencies are installed
4. Check file format compatibility

---

**Built with FastAPI, Gemini API, and modern web technologies**
