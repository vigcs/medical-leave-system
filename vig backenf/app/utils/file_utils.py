import os
import uuid
from cryptography.fernet import Fernet
from fastapi import UploadFile
from typing import Optional
from fastapi.responses import StreamingResponse

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Load or create encryption key
KEY_FILE = os.path.join(UPLOAD_DIR, ".secret.key")
if os.path.exists(KEY_FILE):
    with open(KEY_FILE, "rb") as f:
        SECRET_KEY = f.read()
else:
    SECRET_KEY = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(SECRET_KEY)

fernet = Fernet(SECRET_KEY)


def save_encrypted(file: UploadFile, subfolder: str = "medical_forms") -> str:
    """Encrypt and save uploaded file. Returns relative file path."""
    folder = os.path.join(UPLOAD_DIR, subfolder)
    os.makedirs(folder, exist_ok=True)

    ext = os.path.splitext(file.filename)[1] or ".pdf"
    filename = f"{uuid.uuid4()}{ext}"
    full_path = os.path.join(folder, filename)

    raw = file.file.read()
    encrypted = fernet.encrypt(raw)

    with open(full_path, "wb") as f:
        f.write(encrypted)

    return os.path.relpath(full_path, UPLOAD_DIR)


def load_decrypted(path: str) -> bytes:
    """Load and decrypt file content."""
    full_path = os.path.join(UPLOAD_DIR, path)
    if not os.path.exists(full_path):
        raise FileNotFoundError("File not found")

    with open(full_path, "rb") as f:
        encrypted = f.read()
    return fernet.decrypt(encrypted)


def delete_file(path: str) -> None:
    """Delete a stored file if it exists."""
    full_path = os.path.join(UPLOAD_DIR, path)
    if os.path.exists(full_path):
        os.remove(full_path)
        
def stream_file(path: str, filename: Optional[str] = None) -> StreamingResponse:
    """
    Decrypt and stream a file back to client as a download.
    """
    decrypted_bytes = load_decrypted(path)
    return StreamingResponse(
        iter([decrypted_bytes]),
        media_type="application/pdf",  # or detect mime type dynamically
        headers={"Content-Disposition": f"attachment; filename={filename or os.path.basename(path)}"}
    )