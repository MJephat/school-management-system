from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import (
    get_current_membership,
    require_permission,
)

from app.modules.audit import service
from app.modules.audit.schemas import AuditActivityResponse

router = APIRouter(
    prefix="/audit",
    tags=["Audit Logs"],
)


@router.get(
    "/recent",
    response_model=list[AuditActivityResponse],
)
def recent_activities(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    membership=Depends(get_current_membership),
    _: object = Depends(require_permission("audit.view")),
):
    return service.get_recent_activities(
        db=db,
        school_id=membership.school_id,
        limit=limit,
    )