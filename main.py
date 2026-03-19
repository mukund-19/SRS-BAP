from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import logging
import asyncio
import json
from pathlib import Path
from typing import AsyncGenerator

from config import get_settings
from models.schemas import UploadResponse, ProcessResponse, ErrorResponse
from utils.file_utils import generate_file_id, create_upload_structure, validate_file_type, get_file_extension
from services.text_extractor import extract_text
from services.chunker import chunk_text, save_chunks
from services.rate_limiter import RateLimiter
from services.gemini_client import GeminiClient
from services.merger import merge_outputs
from services.docx_generator import generate_docx

log_dir = Path(__file__).parent.parent / 'logs'
log_dir.mkdir(exist_ok=True)
log_file = log_dir / 'app.log'

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(str(log_file)),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="SRS Document Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

settings = get_settings()
rate_limiter = RateLimiter(max_requests=15, window_seconds=60)
gemini_client = GeminiClient(settings.gemini_api_key, rate_limiter)

processing_status = {}


@app.get("/")
async def root():
    index_path = Path(__file__).parent.parent / "frontend" / "index.html"
    return FileResponse(str(index_path))


@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    if not validate_file_type(file.filename):
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF, DOCX, and TXT are allowed.")

    file_id = generate_file_id()
    dirs = create_upload_structure(file_id)

    file_extension = get_file_extension(file.filename)
    upload_path = f"{dirs['base']}/original{file_extension}"

    try:
        contents = await file.read()
        with open(upload_path, 'wb') as f:
            f.write(contents)

        processing_status[file_id] = {
            "status": "uploaded",
            "filename": file.filename,
            "file_path": upload_path,
            "file_type": file_extension.lstrip('.'),
            "progress": 0,
            "message": "File uploaded successfully"
        }

        logger.info(f"File uploaded: {file.filename} with ID: {file_id}")

        return UploadResponse(
            file_id=file_id,
            filename=file.filename,
            message="File uploaded successfully"
        )

    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


async def generate_progress_events(file_id: str) -> AsyncGenerator[str, None]:
    status_info = processing_status.get(file_id)

    if not status_info:
        yield f"data: {json.dumps({'error': 'File ID not found'})}\n\n"
        return

    try:
        file_path = status_info["file_path"]
        file_type = status_info["file_type"]

        yield f"data: {json.dumps({'status': 'extracting', 'progress': 5, 'message': 'Extracting text from document...'})}\n\n"
        await asyncio.sleep(0.1)

        text = extract_text(file_path, file_type)

        yield f"data: {json.dumps({'status': 'chunking', 'progress': 15, 'message': 'Splitting document into chunks...'})}\n\n"
        await asyncio.sleep(0.1)

        chunks = chunk_text(text, max_words=500)
        total_chunks = len(chunks)

        dirs = create_upload_structure(file_id)
        chunk_files = save_chunks(chunks, dirs["chunks"])

        yield f"data: {json.dumps({'status': 'chunking_complete', 'progress': 20, 'message': f'Created {total_chunks} chunks', 'total_chunks': total_chunks})}\n\n"
        await asyncio.sleep(0.1)

        output_files = []
        for idx, chunk_file in enumerate(chunk_files, 1):
            with open(chunk_file, 'r', encoding='utf-8') as f:
                chunk_content = f.read()

            progress_pct = 20 + int((idx / total_chunks) * 60)
            yield f"data: {json.dumps({'status': 'processing', 'progress': progress_pct, 'message': f'Processing chunk {idx}/{total_chunks}...', 'current_chunk': idx, 'total_chunks': total_chunks})}\n\n"

            output_text = await gemini_client.process_chunk(chunk_content, idx)

            output_file = f"{dirs['outputs']}/output_{idx}.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(output_text)
            output_files.append(output_file)

        yield f"data: {json.dumps({'status': 'merging', 'progress': 85, 'message': 'Merging structured outputs...'})}\n\n"
        await asyncio.sleep(0.1)

        merged_text = merge_outputs(output_files)

        yield f"data: {json.dumps({'status': 'generating', 'progress': 95, 'message': 'Generating DOCX file...'})}\n\n"
        await asyncio.sleep(0.1)

        output_docx = f"{dirs['base']}/final_output.docx"
        generate_docx(merged_text, output_docx)

        processing_status[file_id].update({
            "status": "complete",
            "progress": 100,
            "output_path": output_docx
        })

        yield f"data: {json.dumps({'status': 'complete', 'progress': 100, 'message': 'Processing complete!', 'download_url': f'/download/{file_id}'})}\n\n"

    except Exception as e:
        logger.error(f"Error during processing: {e}")
        processing_status[file_id].update({
            "status": "error",
            "message": str(e)
        })
        yield f"data: {json.dumps({'status': 'error', 'message': str(e)})}\n\n"


@app.get("/progress/{file_id}")
async def stream_progress(file_id: str):
    if file_id not in processing_status:
        raise HTTPException(status_code=404, detail="File ID not found")

    return StreamingResponse(
        generate_progress_events(file_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/download/{file_id}")
async def download_file(file_id: str):
    if file_id not in processing_status:
        raise HTTPException(status_code=404, detail="File ID not found")

    status_info = processing_status[file_id]

    if status_info.get("status") != "complete":
        raise HTTPException(status_code=400, detail="Processing not complete")

    output_path = status_info.get("output_path")

    if not output_path or not Path(output_path).exists():
        raise HTTPException(status_code=404, detail="Output file not found")

    return FileResponse(
        output_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="SRS_output.docx"
    )


frontend_dir = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
