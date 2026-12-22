from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.guardians.models import Guardian, StudentGuardian
from app.modules.students.models import Student


def create_guardian(db: Session, school_id: UUID, data):
    guardian = Guardian(
        school_id=school_id,
        **data.model_dump(),
    )

    db.add(guardian)
    db.commit()
    db.refresh(guardian)
    return guardian


def list_guardians(db: Session, school_id: UUID):
    return db.scalars(
        select(Guardian)
        .where(Guardian.school_id == school_id)
        .order_by(Guardian.first_name, Guardian.last_name)
    ).all()


def get_guardian(db: Session, school_id: UUID, guardian_id: UUID):
    guardian = db.scalar(
        select(Guardian).where(
            Guardian.id == guardian_id,
            Guardian.school_id == school_id,
        )
    )

    if not guardian:
        raise HTTPException(
            status_code=404,
            detail="Guardian not found",
        )

    return guardian


def update_guardian(
    db: Session,
    school_id: UUID,
    guardian_id: UUID,
    data,
):
    guardian = get_guardian(db, school_id, guardian_id)

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(guardian, field, value)

    db.commit()
    db.refresh(guardian)
    return guardian


def link_guardian_to_student(
    db: Session,
    school_id: UUID,
    student_id: UUID,
    data,
):
    student = db.scalar(
        select(Student).where(
            Student.id == student_id,
            Student.school_id == school_id,
        )
    )

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    guardian = get_guardian(db, school_id, data.guardian_id)

    existing = db.scalar(
        select(StudentGuardian).where(
            StudentGuardian.school_id == school_id,
            StudentGuardian.student_id == student_id,
            StudentGuardian.guardian_id == guardian.id,
        )
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="This guardian is already linked to the student",
        )

    if data.is_primary:
        db.query(StudentGuardian).filter(
            StudentGuardian.school_id == school_id,
            StudentGuardian.student_id == student_id,
            StudentGuardian.is_primary.is_(True),
        ).update(
            {"is_primary": False},
            synchronize_session=False,
        )

    link = StudentGuardian(
        school_id=school_id,
        student_id=student_id,
        **data.model_dump(),
    )

    db.add(link)
    db.commit()
    db.refresh(link)
    return link


def list_student_guardians(
    db: Session,
    school_id: UUID,
    student_id: UUID,
):
    student = db.scalar(
        select(Student).where(
            Student.id == student_id,
            Student.school_id == school_id,
        )
    )

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return db.scalars(
        select(StudentGuardian).where(
            StudentGuardian.school_id == school_id,
            StudentGuardian.student_id == student_id,
        )
    ).all()


def update_student_guardian(
    db: Session,
    school_id: UUID,
    student_id: UUID,
    link_id: UUID,
    data,
):
    link = db.scalar(
        select(StudentGuardian).where(
            StudentGuardian.id == link_id,
            StudentGuardian.school_id == school_id,
            StudentGuardian.student_id == student_id,
        )
    )

    if not link:
        raise HTTPException(status_code=404, detail="Guardian link not found")

    changes = data.model_dump(exclude_unset=True)

    if changes.get("is_primary") is True:
        db.query(StudentGuardian).filter(
            StudentGuardian.school_id == school_id,
            StudentGuardian.student_id == student_id,
            StudentGuardian.id != link_id,
            StudentGuardian.is_primary.is_(True),
        ).update(
            {"is_primary": False},
            synchronize_session=False,
        )

    for field, value in changes.items():
        setattr(link, field, value)

    db.commit()
    db.refresh(link)
    return link


def unlink_guardian(
    db: Session,
    school_id: UUID,
    student_id: UUID,
    link_id: UUID,
):
    link = db.scalar(
        select(StudentGuardian).where(
            StudentGuardian.id == link_id,
            StudentGuardian.school_id == school_id,
            StudentGuardian.student_id == student_id,
        )
    )

    if not link:
        raise HTTPException(status_code=404, detail="Guardian link not found")

    db.delete(link)
    db.commit()
    return {"message": "Guardian unlinked from student successfully"}
