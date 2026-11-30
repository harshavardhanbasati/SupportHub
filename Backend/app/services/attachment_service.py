import os
import re
import uuid

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.models.attachment import Attachment
from app.models.enums import UserRole
from app.models.ticket import Ticket
from app.models.user import User
from app.services.storage_service import (
    download_private_bytes,
    upload_private_bytes,
)


ALLOWED_EXTENSIONS: dict[str, set[str]] = {
    ".png": {"image/png"},
    ".jpg": {"image/jpeg"},
    ".jpeg": {"image/jpeg"},
    ".gif": {"image/gif"},
    ".webp": {"image/webp"},
    ".pdf": {"application/pdf"},
    ".txt": {"text/plain"},
    ".csv": {"text/csv", "text/plain", "application/vnd.ms-excel"},
    ".log": {"text/plain"},
    ".zip": {"application/zip", "application/x-zip-compressed"},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    },
}


def _sanitize_filename(filename: str) -> str:
    base = os.path.basename(filename or "attachment")
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base).strip("._")
    return cleaned[:180] or "attachment"


def _validate_file_signature(ext: str, data: bytes) -> bool:
    if ext == ".png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in (".jpg", ".jpeg"):
        return data.startswith(b"\xff\xd8\xff")
    if ext == ".gif":
        return data.startswith((b"GIF87a", b"GIF89a"))
    if ext == ".webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if ext == ".pdf":
        return data.startswith(b"%PDF-")
    if ext in (".zip", ".docx"):
        return data.startswith((b"PK\x03\x04", b"PK\x05\x06"))
    if ext in (".txt", ".csv", ".log"):
        return b"\x00" not in data[:4096]
    return False


def serialize_attachment(att: Attachment) -> dict:
    return {
        "id": att.id,
        "ticket_id": att.ticket_id,
        "uploader_id": att.uploader_id,
        "uploader_name": att.uploader.name if att.uploader else None,
        "original_name": att.original_name,
        "content_type": att.content_type,
        "size": att.size,
        "created_at": att.created_at,
    }


def list_ticket_attachments(db: Session, ticket: Ticket) -> list[dict]:
    rows = list(
        db.scalars(
            select(Attachment)
            .options(joinedload(Attachment.uploader))
            .where(Attachment.ticket_id == ticket.id)
            .order_by(Attachment.created_at.asc(), Attachment.id.asc())
        ).all()
    )
    return [serialize_attachment(a) for a in rows]


async def create_ticket_attachment(
    db: Session,
    *,
    ticket: Ticket,
    uploader: User,
    upload: UploadFile,
) -> dict:
    safe_name = _sanitize_filename(upload.filename or "file")
    _, ext = os.path.splitext(safe_name.lower())

    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"File extension '{ext or 'none'}' is not allowed")

    declared_type = (upload.content_type or "application/octet-stream").lower().split(";")[0].strip()
    if declared_type not in ALLOWED_EXTENSIONS[ext]:
        raise ValueError("Declared content type does not match file extension")

    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    data = await upload.read(max_bytes + 1)

    if not data:
        raise ValueError("Uploaded file is empty")
    if len(data) > max_bytes:
        raise OverflowError(
            f"File exceeds maximum allowed size of {settings.max_upload_size_mb} MB"
        )

    if not _validate_file_signature(ext, data):
        raise ValueError("File content does not match its declared file type")

    storage_path = f"tickets/{ticket.id}/{uuid.uuid4().hex}_{safe_name}"
    upload_private_bytes(
        storage_path=storage_path,
        data=data,
        content_type=declared_type,
    )

    record = Attachment(
        ticket_id=ticket.id,
        uploader_id=uploader.id,
        original_name=safe_name,
        storage_path=storage_path,
        content_type=declared_type,
        size=len(data),
    )
    db.add(record)
    db.commit()

    saved = db.scalar(
        select(Attachment)
        .options(joinedload(Attachment.uploader))
        .where(Attachment.id == record.id)
    )
    return serialize_attachment(saved)  # type: ignore[arg-type]


def get_authorized_attachment_download(
    db: Session,
    *,
    attachment_id: int,
    current_user: User,
) -> tuple[Attachment, bytes]:
    att = db.scalar(
        select(Attachment)
        .options(joinedload(Attachment.ticket))
        .where(Attachment.id == attachment_id)
    )
    if not att:
        raise LookupError("Attachment not found")

    if (
        current_user.role == UserRole.CUSTOMER
        and att.ticket.customer_id != current_user.id
    ):
        raise LookupError("Attachment not found")

    content = download_private_bytes(att.storage_path)
    return att, content
