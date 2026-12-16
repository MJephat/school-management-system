
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.modules.academics.models import (
    GradeLevel,
    Stream,
    Department,
    Pathway,
    Subject,
    Classroom,
    ClassSubject,
)
from app.models.academic_year import AcademicYear


def ensure_school_record(db: Session, model, record_id, school_id, label):
    record = db.query(model).filter(
        model.id == record_id,
        model.school_id == school_id,
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"{label} not found in this school",
        )

    return record


def create_record(db: Session, model, data: dict, school_id):
    record = model(**data, school_id=school_id)
    db.add(record)

    try:
        db.commit()
        db.refresh(record)
        return record
    except Exception:
        db.rollback()
        raise


def list_records(db: Session, model, school_id):
    return db.query(model).filter(
        model.school_id == school_id
    ).order_by(model.created_at.desc()).all()


def create_subject(db: Session, data, school_id):
    if data.department_id:
        ensure_school_record(
            db, Department, data.department_id, school_id, "Department"
        )

    return create_record(
        db, Subject, data.model_dump(), school_id
    )


def create_classroom(db: Session, data, school_id):
    ensure_school_record(
        db, GradeLevel, data.grade_level_id, school_id, "Grade level"
    )

    if data.stream_id:
        ensure_school_record(
            db, Stream, data.stream_id, school_id, "Stream"
        )

    academic_year = db.query(AcademicYear).filter(
        AcademicYear.id == data.academic_year_id,
        AcademicYear.school_id == school_id,
    ).first()

    if not academic_year:
        raise HTTPException(
            status_code=404,
            detail="Academic year not found in this school",
        )

    return create_record(
        db, Classroom, data.model_dump(), school_id
    )


def create_class_subject(db: Session, data, school_id):
    ensure_school_record(
        db, Classroom, data.classroom_id, school_id, "Classroom"
    )

    ensure_school_record(
        db, Subject, data.subject_id, school_id, "Subject"
    )

    return create_record(
        db, ClassSubject, data.model_dump(), school_id
    )
