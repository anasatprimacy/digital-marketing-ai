"""Approval workflow API routes."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from db.session import get_db
from models.content import ContentPiece, ApprovalAction
from models.user import User
from schemas.content import ApprovalRequest, ApprovalOut
from core.deps import get_current_user

router = APIRouter(prefix="/approval", tags=["Approval"])


@router.post("/{content_id}", response_model=ApprovalOut)
async def review_content(
    content_id: UUID,
    payload: ApprovalRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Approve, reject, or request revision for a content piece."""
    result = await db.execute(select(ContentPiece).where(ContentPiece.id == content_id))
    piece = result.scalar_one_or_none()
    if not piece:
        raise HTTPException(status_code=404, detail="Content not found")

    # Map action to content status
    status_map = {
        "approved": "approved",
        "rejected": "rejected",
        "revision_requested": "pending",
    }
    if payload.action not in status_map:
        raise HTTPException(status_code=400, detail="Invalid action")

    piece.status = status_map[payload.action]

    action = ApprovalAction(
        content_id=content_id,
        reviewer_id=current_user.id,
        action=payload.action,
        notes=payload.notes,
    )
    db.add(action)
    await db.commit()
    await db.refresh(action)
    return action
