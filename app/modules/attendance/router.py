
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_permission

from app.modules.attendance import service
from app.modules.attendance.schemas import (
    AttendanceSessionCreate,
    AttendanceSessionResponse,
    AttendanceItemResponse,
    AttendanceUpdate,
)

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance Management"],
)


@router.post(
    "/sessions",
    response_model=AttendanceSessionResponse,
    status_code=201,
)
def create_session(
    data: AttendanceSessionCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("attendance.manage")),
):
    return service.create_attendance_session(
        db,
        membership.school_id,
        membership.user_id,
        data,
    )


@router.get(
    "/sessions",
    response_model=list[AttendanceSessionResponse],
)
def list_sessions(
    classroom_id: UUID | None = None,
    attendance_date: date | None = None,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("attendance.view")),
):
    return service.list_attendance_sessions(
        db,
        membership.school_id,
        classroom_id,
        attendance_date,
    )


@router.get(
    "/sessions/{session_id}",
    response_model=AttendanceSessionResponse,
)
def get_session(
    session_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("attendance.view")),
):
    return service.get_attendance_session(
        db,
        membership.school_id,
        session_id,
    )


@router.get(
    "/sessions/{session_id}/records",
    response_model=list[AttendanceItemResponse],
)
def get_session_records(
    session_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("attendance.view")),
):
    return service.list_session_records(
        db,
        membership.school_id,
        session_id,
    )


@router.patch(
    "/sessions/{session_id}/records/{attendance_id}",
    response_model=AttendanceItemResponse,
)
def update_record(
    session_id: UUID,
    attendance_id: UUID,
    data: AttendanceUpdate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("attendance.manage")),
):
    return service.update_attendance_record(
        db,
        membership.school_id,
        session_id,
        attendance_id,
        data.status,
        data.remarks,
    )


@router.patch(
    "/sessions/{session_id}/submit",
    response_model=AttendanceSessionResponse,
)
def submit_session(
    session_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("attendance.manage")),
):
    return service.change_session_status(
        db,
        membership.school_id,
        session_id,
        "submitted",
    )


@router.patch(
    "/sessions/{session_id}/reopen",
    response_model=AttendanceSessionResponse,
)
def reopen_session(
    session_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("attendance.manage")),
):
    return service.change_session_status(
        db,
        membership.school_id,
        session_id,
        "open",
    )


@router.patch(
    "/sessions/{session_id}/lock",
    response_model=AttendanceSessionResponse,
)
def lock_session(
    session_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("attendance.manage")),
):
    return service.change_session_status(
        db,
        membership.school_id,
        session_id,
        "locked",
    )
