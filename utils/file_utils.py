import os
import uuid
from pathlib import Path


def generate_file_id() -> str:
    return str(uuid.uuid4())


def create_upload_structure(file_id: str, base_path: str = "uploads") -> dict:
    base_dir = Path(base_path) / file_id
    chunks_dir = base_dir / "chunks"
    outputs_dir = base_dir / "outputs"

    base_dir.mkdir(parents=True, exist_ok=True)
    chunks_dir.mkdir(exist_ok=True)
    outputs_dir.mkdir(exist_ok=True)

    return {
        "base": str(base_dir),
        "chunks": str(chunks_dir),
        "outputs": str(outputs_dir)
    }


def get_file_extension(filename: str) -> str:
    return Path(filename).suffix.lower()


def validate_file_type(filename: str) -> bool:
    allowed_extensions = {".pdf", ".docx", ".txt"}
    return get_file_extension(filename) in allowed_extensions
