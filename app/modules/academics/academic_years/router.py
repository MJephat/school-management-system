from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import get_current_membership

from app.modules.academics.academic_years import service
from app.modules.academics.academic_years.schemas import (
    AcademicYearCreate,
    AcademicYearUpdate,
    AcademicYearResponse,
)

router = APIRouter(
    prefix="/academic-years",
    tags=["Academic Years"],
)


@router.post(
    "",
    response_model=AcademicYearResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_academic_year(
    data: AcademicYearCreate,
    db: Session = Depends(get_db),
    membership=Depends(get_current_membership),
):
    return service.create_academic_year(
        db,
        data,
        membership.school_id,
    )


@router.get("", response_model=list[AcademicYearResponse])
def get_academic_years(
    db: Session = Depends(get_db),
    membership=Depends(get_current_membership),
):
    return service.list_academic_years(
        db,
        membership.school_id,
    )


@router.get("/{year_id}", response_model=AcademicYearResponse)
def get_academic_year(
    year_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(get_current_membership),
):
    return service.get_academic_year(
        db,
        year_id,
        membership.school_id,
    )


@router.patch("/{year_id}", response_model=AcademicYearResponse)
def update_academic_year(
    year_id: UUID,
    data: AcademicYearUpdate,
    db: Session = Depends(get_db),
    membership=Depends(get_current_membership),
):
    return service.update_academic_year(
        db,
        year_id,
        membership.school_id,
        data,
    )


@router.patch(
    "/{year_id}/set-current",
    response_model=AcademicYearResponse,
)
def set_current_academic_year(
    year_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(get_current_membership),
):
    return service.set_current_academic_year(
        db,
        year_id,
        membership.school_id,
    )
