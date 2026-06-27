import uuid
from pathlib import Path

from app.core.config import settings


def save_upload(case_id: uuid.UUID, original_filename: str, content: bytes) -> tuple[str, str]:
    """
    Saves a file under UPLOAD_DIR/{case_id}/{uuid}_{original_filename} and
    returns (stored_filename, absolute_path). Kept as a thin standalone
    function (not a class) so swapping local disk for S3/Supabase Storage
    later only means changing this one module.
    """
    case_dir = Path(settings.UPLOAD_DIR) / str(case_id)
    case_dir.mkdir(parents=True, exist_ok=True)

    safe_name = Path(original_filename).name  # strips any path components
    stored_name = f"{uuid.uuid4()}_{safe_name}"
    file_path = case_dir / stored_name

    file_path.write_bytes(content)
    return stored_name, str(file_path)


def delete_upload(file_path: str) -> None:
    path = Path(file_path)
    if path.exists():
        path.unlink()
