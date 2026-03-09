from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.domain import ApprovalRequest, Post

class ApprovalService:
    @staticmethod
    async def update_approval_status(db: AsyncSession, post_id: int, status: str, comments: str = None, reviewer: str = "Admin") -> ApprovalRequest:
        """Record human review decisions and mutate Post status."""
        
        # Find Post & Update
        result = await db.execute(select(Post).where(Post.id == post_id))
        post = result.scalar_one_or_none()
        if not post:
            return None
            
        post.status = status
        
        # Create Trail
        approval = ApprovalRequest(
            post_id=post_id,
            reviewed_by=reviewer,
            status=status,
            comments=comments
        )
        db.add(approval)
        await db.commit()
        await db.refresh(approval)
        
        return approval

approval_service = ApprovalService()
