from uuid import UUID

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.user import User


def get_recent_activities(
    db: Session,
    school_id: UUID,
    limit: int = 10,
):
    records = (
        db.query(AuditLog, User)
        .outerjoin(User, AuditLog.user_id == User.id)
        .filter(AuditLog.school_id == school_id)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )

    activities = []

    for audit, user in records:
        activities.append({
            "id": str(audit.id),
            "action": audit.action,
            "entity_type": audit.entity_type,
            "entity_id": audit.entity_id,
            "details": audit.details,
            "user_name": (
                f"{user.first_name} {user.last_name}"
                if user else "System"
            ),
            "created_at": audit.created_at,
        })

    return activities