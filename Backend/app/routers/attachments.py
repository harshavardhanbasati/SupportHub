from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.attachment import AttachmentResponse
from app.services.attachment_service import (
    create_ticket_attachment,
    get_authorized_attachment_download,
    list_ticket_attachments,
)
from app.services.ticket_service import get_ticket


router = APIRouter(tags=["Attachments"])


@router.get(
    "/tickets/{ticket_id}/attachments/",
    response_model=list[AttachmentResponse],
)
def get_attachments(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = get_ticket(db, ticket_id, current_user)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return list_ticket_attachments(db, ticket)


@router.post(
    "/tickets/{ticket_id}/attachments/",
    response_model=AttachmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_attachment(
    ticket_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = get_ticket(db, ticket_id, current_user)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    try:
        return await create_ticket_attachment(
            db=db,
            ticket=ticket,
            uploader=current_user,
            upload=file,
        )
    except OverflowError as exc:
        raise HTTPException(status_code=413, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.get("/attachments/{attachment_id}/download")
def download_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        att, content = get_authorized_attachment_download(
            db,
            attachment_id=attachment_id,
            current_user=current_user,
        )
    except LookupError:
        raise HTTPException(status_code=404, detail="Attachment not found")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Attachment file missing")

    return Response(
        content=content,
        media_type=att.content_type,
        headers={
            "Content-Disposition": f'attachment; filename="{att.original_name}"',
            "X-Content-Type-Options": "nosniff",
        },
    )
