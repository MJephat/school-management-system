
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_permission

from app.modules.timetable import service
from app.modules.timetable.schemas import (
    PeriodCreate,
    PeriodResponse,
    TimetableCreate,
    TimetableResponse,
    TimetableEntryCreate,
    TimetableEntryResponse,
)

router = APIRouter(
    prefix="/timetables",
    tags=["Timetable Management"],
)


# PERIODS

@router.post(
    "/periods",
    response_model=PeriodResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_period(
    data: PeriodCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.manage")),
):
    return service.create_period(
        db,
        membership.school_id,
        data,
    )


@router.get("/periods", response_model=list[PeriodResponse])
def list_periods(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.view")),
):
    return service.list_periods(
        db,
        membership.school_id,
    )


# TIMETABLES

@router.post(
    "",
    response_model=TimetableResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_timetable(
    data: TimetableCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.manage")),
):
    return service.create_timetable(
        db,
        membership.school_id,
        data,
    )


@router.get("", response_model=list[TimetableResponse])
def list_timetables(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.view")),
):
    return service.list_timetables(
        db,
        membership.school_id,
    )


@router.get("/{timetable_id}", response_model=TimetableResponse)
def get_timetable(
    timetable_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.view")),
):
    return service.get_timetable(
        db,
        membership.school_id,
        timetable_id,
    )


# TIMETABLE ENTRIES

@router.post(
    "/{timetable_id}/entries",
    response_model=TimetableEntryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_timetable_entry(
    timetable_id: UUID,
    data: TimetableEntryCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.manage")),
):
    return service.add_timetable_entry(
        db,
        membership.school_id,
        timetable_id,
        data,
    )


@router.get(
    "/{timetable_id}/entries",
    response_model=list[TimetableEntryResponse],
)
def list_timetable_entries(
    timetable_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.view")),
):
    return service.list_timetable_entries(
        db,
        membership.school_id,
        timetable_id,
    )


@router.delete("/{timetable_id}/entries/{entry_id}")
def delete_timetable_entry(
    timetable_id: UUID,
    entry_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.manage")),
):
    return service.delete_timetable_entry(
        db,
        membership.school_id,
        timetable_id,
        entry_id,
    )


# PUBLISHING

@router.patch(
    "/{timetable_id}/publish",
    response_model=TimetableResponse,
)
def publish_timetable(
    timetable_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.manage")),
):
    return service.publish_timetable(
        db,
        membership.school_id,
        timetable_id,
    )


@router.patch(
    "/{timetable_id}/archive",
    response_model=TimetableResponse,
)
def archive_timetable(
    timetable_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("timetable.manage")),
):
    return service.archive_timetable(
        db,
        membership.school_id,
        timetable_id,
    )
