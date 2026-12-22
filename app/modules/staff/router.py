
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_permission

from app.modules.staff import service
from app.modules.staff.schemas import (
    StaffCreate,
    StaffUpdate,
    StaffResponse,
    TeacherProfileCreate,
    TeacherProfileResponse,
    TeacherSubjectCreate,
    TeacherSubjectResponse,
)

router = APIRouter(
    prefix="/staff",
    tags=["Staff & Teachers"],
)


# STAFF ENDPOINTS

@router.post(
    "",
    response_model=StaffResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_staff(
    data: StaffCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.manage")),
):
    return service.create_staff(
        db,
        membership.school_id,
        data,
    )


@router.get("", response_model=list[StaffResponse])
def list_staff(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.view")),
):
    return service.list_staff(
        db,
        membership.school_id,
    )


@router.get("/{staff_id}", response_model=StaffResponse)
def get_staff(
    staff_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.view")),
):
    return service.get_staff(
        db,
        membership.school_id,
        staff_id,
    )


@router.patch("/{staff_id}", response_model=StaffResponse)
def update_staff(
    staff_id: UUID,
    data: StaffUpdate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.manage")),
):
    return service.update_staff(
        db,
        membership.school_id,
        staff_id,
        data,
    )


# TEACHER ENDPOINTS

@router.post(
    "/{staff_id}/teacher-profile",
    response_model=TeacherProfileResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_teacher_profile(
    staff_id: UUID,
    data: TeacherProfileCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.manage")),
):
    return service.create_teacher_profile(
        db,
        membership.school_id,
        staff_id,
        data,
    )


@router.get(
    "/teachers",
    response_model=list[TeacherProfileResponse],
)
def list_teachers(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.view")),
):
    return service.list_teachers(
        db,
        membership.school_id,
    )


@router.get(
    "/teachers/{teacher_id}",
    response_model=TeacherProfileResponse,
)
def get_teacher_profile(
    teacher_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.view")),
):
    return service.get_teacher_profile(
        db,
        membership.school_id,
        teacher_id,
    )


# TEACHER SUBJECT ASSIGNMENTS

@router.post(
    "/teachers/{teacher_id}/subjects",
    response_model=TeacherSubjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def assign_teacher_subject(
    teacher_id: UUID,
    data: TeacherSubjectCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.manage")),
):
    return service.assign_teacher_subject(
        db,
        membership.school_id,
        teacher_id,
        data.subject_id,
    )


@router.get(
    "/teachers/{teacher_id}/subjects",
    response_model=list[TeacherSubjectResponse],
)
def list_teacher_subjects(
    teacher_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.view")),
):
    return service.list_teacher_subjects(
        db,
        membership.school_id,
        teacher_id,
    )


@router.delete(
    "/teachers/{teacher_id}/subjects/{assignment_id}",
)
def remove_teacher_subject(
    teacher_id: UUID,
    assignment_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("staff.manage")),
):
    return service.remove_teacher_subject(
        db,
        membership.school_id,
        teacher_id,
        assignment_id,
    )
