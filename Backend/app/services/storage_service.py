from pathlib import Path
from urllib.parse import quote
import urllib.error
import urllib.request

from app.core.config import settings


def _use_supabase_storage() -> bool:
    return bool(settings.supabase_url and settings.supabase_service_role_key)


def _local_file_path(storage_path: str) -> Path:
    base = Path(settings.upload_dir).resolve()
    target = (base / storage_path).resolve()
    if base not in target.parents and target != base:
        raise ValueError("Invalid storage path")
    return target


def upload_private_bytes(
    *,
    storage_path: str,
    data: bytes,
    content_type: str,
) -> None:
    if _use_supabase_storage():
        base_url = settings.supabase_url.rstrip("/")  # type: ignore[union-attr]
        bucket = quote(settings.supabase_storage_bucket, safe="")
        encoded_path = quote(storage_path, safe="/")
        url = f"{base_url}/storage/v1/object/{bucket}/{encoded_path}"
        req = urllib.request.Request(
            url,
            data=data,
            method="POST",
            headers={
                "Authorization": f"Bearer {settings.supabase_service_role_key}",
                "apikey": settings.supabase_service_role_key or "",
                "Content-Type": content_type,
                "x-upsert": "false",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status not in (200, 201):
                    raise RuntimeError(f"Storage upload failed with status {resp.status}")
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"Storage upload failed: {exc.code}") from exc
        return

    target = _local_file_path(storage_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def download_private_bytes(storage_path: str) -> bytes:
    if _use_supabase_storage():
        base_url = settings.supabase_url.rstrip("/")  # type: ignore[union-attr]
        bucket = quote(settings.supabase_storage_bucket, safe="")
        encoded_path = quote(storage_path, safe="/")
        url = f"{base_url}/storage/v1/object/{bucket}/{encoded_path}"
        req = urllib.request.Request(
            url,
            method="GET",
            headers={
                "Authorization": f"Bearer {settings.supabase_service_role_key}",
                "apikey": settings.supabase_service_role_key or "",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise FileNotFoundError("Stored file not found") from exc
            raise RuntimeError(f"Storage download failed: {exc.code}") from exc

    target = _local_file_path(storage_path)
    if not target.is_file():
        raise FileNotFoundError("Stored file not found")
    return target.read_bytes()
