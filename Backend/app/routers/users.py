from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.permissions import (
    get_current_user,
    require_admin,
    require_agent,
)
from app.db.database import get_db
from app.models.audit_log import AuditLog
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.user import (
    AuditLogResponse,
    UserProfileUpdate,
    UserResponse,
    UserRoleUpdate,
)
from app.services.audit_service import record_audit_log


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
def current_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.patch("/me", response_model=UserResponse)
def update_profile(
    payload: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    current_user.name = payload.name.strip()
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get(
    "/agents",
    response_model=list[UserResponse],
)
def list_agents(
    db: Session = Depends(get_db),
    _staff: User = Depends(require_agent),
):
    return list(
        db.scalars(
            select(User)
            .where(
                User.is_active.is_(True),
                User.role.in_([UserRole.AGENT, UserRole.ADMIN]),
            )
            .order_by(User.name.asc())
        ).all()
    )


@router.get(
    "/audit-logs",
    response_model=list[AuditLogResponse],
)
def list_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    return list(
        db.scalars(
            select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
        ).all()
    )


@router.get(
    "/",
    response_model=list[UserResponse],
)
def list_users(
    role: UserRole | None = None,
    is_active: bool | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    query = select(User).order_by(User.created_at.desc())

    if role is not None:
        query = query.where(User.role == role)
    if is_active is not None:
        query = query.where(User.is_active == is_active)
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.where(
            or_(User.name.ilike(term), User.email.ilike(term))
        )

    return list(db.scalars(query).all())


@router.patch(
    "/{user_id}/role",
    response_model=UserResponse,
)
def update_user_role(
    user_id: int,
    payload: UserRoleUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = db.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    if user.id == admin.id and payload.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=400,
            detail="You cannot demote your own administrator account",
        )

    old_role = user.role
    if old_role != payload.role:
        user.role = payload.role
        record_audit_log(
            db,
            actor_id=admin.id,
            action="user.role_updated",
            target_type="user",
            target_id=user.id,
            details=f"Role changed from {old_role.value} to {payload.role.value}",
        )
        db.commit()
        db.refresh(user)

    return user


@router.patch(
    "/{user_id}/deactivate",
    response_model=UserResponse,
)
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if user_id == admin.id:
        raise HTTPException(
            status_code=400,
            detail="You cannot deactivate your own account",
        )

    user = db.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    if user.is_active:
        user.is_active = False
        record_audit_log(
            db,
            actor_id=admin.id,
            action="user.deactivated",
            target_type="user",
            target_id=user.id,
            details=f"Deactivated user {user.email}",
        )
        db.commit()
        db.refresh(user)

    return user


@router.patch(
    "/{user_id}/activate",
    response_model=UserResponse,
)
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = db.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    if not user.is_active:
        user.is_active = True
        record_audit_log(
            db,
            actor_id=admin.id,
            action="user.activated",
            target_type="user",
            target_id=user.id,
            details=f"Activated user {user.email}",
        )
        db.commit()
        db.refresh(user)

    return user
