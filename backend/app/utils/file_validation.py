from fastapi import UploadFile

from app.core.config import settings
from app.utils.exceptions import UnsupportedFileTypeError, FileTooLargeError

ALLOWED_EXTENSIONS = {"pdf", "docx", "jpg", "jpeg", "png"}

# Magic-byte signatures — a quick sanity check that the file content actually
# matches its claimed extension, without pulling in a system dependency like
# libmagic (which is awkward to install on Windows, where this project is
# primarily being run during development).
_SIGNATURES: dict[str, list[bytes]] = {
    "pdf": [b"%PDF"],
    "png": [b"\x89PNG\r\n\x1a\n"],
    "jpg": [b"\xff\xd8\xff"],
    "jpeg": [b"\xff\xd8\xff"],
    "docx": [b"PK\x03\x04"],  # docx is a zip archive
}


def get_extension(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def validate_upload(file: UploadFile, content: bytes) -> str:
    """Returns the validated extension, or raises a clear HTTP error."""
    extension = get_extension(file.filename or "")
    if extension not in ALLOWED_EXTENSIONS:
        raise UnsupportedFileTypeError(
            detail=f"'.{extension}' files aren't supported. Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}."
        )

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise FileTooLargeError(detail=f"File exceeds the {settings.MAX_UPLOAD_SIZE_MB}MB limit.")

    signatures = _SIGNATURES.get(extension, [])
    if signatures and not any(content.startswith(sig) for sig in signatures):
        raise UnsupportedFileTypeError(
            detail=f"This file's content doesn't match a valid .{extension} file."
        )

    return extension
