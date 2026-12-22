
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_permission

from app.modules.guardians import service
from app.modules.guardians.schemas import (
    GuardianCreate,
    GuardianUpdate,
    GuardianResponse,
    StudentGuardianCreate,
    StudentGuardianUpdate,
    StudentGuardianResponse,
)

router = APIRouter(
    prefix="/guardians",
    tags=["Guardians"],
)


@router.post(
    "",
    response_model=GuardianResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_guardian(
    data: GuardianCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("guardians.manage")),
):
    return service.create_guardian(
        db,
        membership.school_id,
        data,
    )


@router.get("", response_model=list[GuardianResponse])
def list_guardians(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("guardians.view")),
):
    return service.list_guardians(
        db,
        membership.school_id,
    )


@router.get("/{guardian_id}", response_model=GuardianResponse)
def get_guardian(
    guardian_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("guardians.view")),
):
    return service.get_guardian(
        db,
        membership.school_id,
        guardian_id,
    )


@router.patch("/{guardian_id}", response_model=GuardianResponse)
def update_guardian(
    guardian_id: UUID,
    data: GuardianUpdate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("guardians.manage")),
):
    return service.update_guardian(
        db,
        membership.school_id,
        guardian_id,
        data,
    )


@router.post(
    "/students/{student_id}",
    response_model=StudentGuardianResponse,
    status_code=status.HTTP_201_CREATED,
)
def link_guardian_to_student(
    student_id: UUID,
    data: StudentGuardianCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("guardians.manage")),
):
    return service.link_guardian_to_student(
        db,
        membership.school_id,
        student_id,
        data,
    )


@router.get(
    "/students/{student_id}",
    response_model=list[StudentGuardianResponse],
)
def list_student_guardians(
    student_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("guardians.view")),
):
    return service.list_student_guardians(
        db,
        membership.school_id,
        student_id,
    )


@router.patch(
    "/students/{student_id}/{link_id}",
    response_model=StudentGuardianResponse,
)
def update_student_guardian(
    student_id: UUID,
    link_id: UUID,
    data: StudentGuardianUpdate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("guardians.manage")),
):
    return service.update_student_guardian(
        db,
        membership.school_id,
        student_id,
        link_id,
        data,
    )


@router.delete("/students/{student_id}/{link_id}")
def unlink_guardian_from_student(
    student_id: UUID,
    link_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("guardians.manage")),
):
    return service.unlink_guardian(
        db,
        membership.school_id,
        student_id,
        link_id,
    )
