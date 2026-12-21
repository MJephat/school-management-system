
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_permission

from app.modules.students import service
from app.modules.students.schemas import (
    StudentCreate,
    StudentUpdate,
    StudentResponse,
    EnrollmentCreate,
    EnrollmentResponse,
    ClassPlacementCreate,
    ClassHistoryResponse,
)

router = APIRouter(
    prefix="/students",
    tags=["Student Management"],
)


@router.post(
    "",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_student(
    data: StudentCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("students.create")),
):
    return service.create_student(
        db,
        data,
        membership.school_id,
    )


@router.get("", response_model=list[StudentResponse])
def get_students(
    search: str | None = Query(default=None, max_length=100),
    student_status: str | None = Query(default=None),
    db: Session = Depends(get_db),
    membership=Depends(require_permission("students.view")),
):
    return service.list_students(
        db,
        membership.school_id,
        search,
        student_status,
    )


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("students.view")),
):
    return service.get_student(
        db,
        student_id,
        membership.school_id,
    )


@router.patch("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: UUID,
    data: StudentUpdate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("students.update")),
):
    return service.update_student(
        db,
        student_id,
        membership.school_id,
        data,
    )


@router.post(
    "/{student_id}/enrollments",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def enroll_student(
    student_id: UUID,
    data: EnrollmentCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("students.update")),
):
    return service.create_enrollment(
        db,
        student_id,
        membership.school_id,
        data,
    )


@router.get(
    "/{student_id}/enrollments",
    response_model=list[EnrollmentResponse],
)
def get_enrollments(
    student_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("students.view")),
):
    return service.get_student_enrollments(
        db,
        student_id,
        membership.school_id,
    )


@router.post(
    "/{student_id}/class-placement",
    response_model=ClassHistoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def place_student(
    student_id: UUID,
    data: ClassPlacementCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("students.update")),
):
    return service.place_student_in_class(
        db,
        student_id,
        membership.school_id,
        data,
    )


@router.get(
    "/{student_id}/class-history",
    response_model=list[ClassHistoryResponse],
)
def get_class_history(
    student_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("students.view")),
):
    return service.get_student_class_history(
        db,
        student_id,
        membership.school_id,
    )
