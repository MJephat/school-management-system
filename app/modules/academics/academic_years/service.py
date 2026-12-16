
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.academic_year import AcademicYear


def list_academic_years(db: Session, school_id: UUID):
    return db.query(AcademicYear).filter(
        AcademicYear.school_id == school_id
    ).order_by(AcademicYear.start_date.desc()).all()


def get_academic_year(
    db: Session,
    year_id: UUID,
    school_id: UUID,
):
    year = db.query(AcademicYear).filter(
        AcademicYear.id == year_id,
        AcademicYear.school_id == school_id,
    ).first()

    if not year:
        raise HTTPException(
            status_code=404,
            detail="Academic year not found",
        )

    return year


def validate_no_overlap(
    db: Session,
    school_id: UUID,
    start_date,
    end_date,
    exclude_id=None,
):
    query = db.query(AcademicYear).filter(
        AcademicYear.school_id == school_id,
        AcademicYear.start_date <= end_date,
        AcademicYear.end_date >= start_date,
    )

    if exclude_id:
        query = query.filter(AcademicYear.id != exclude_id)

    if query.first():
        raise HTTPException(
            status_code=409,
            detail="Academic year dates overlap an existing academic year",
        )


def create_academic_year(db: Session, data, school_id: UUID):
    validate_no_overlap(
        db,
        school_id,
        data.start_date,
        data.end_date,
    )

    year = AcademicYear(
        school_id=school_id,
        **data.model_dump(),
    )

    db.add(year)

    try:
        db.commit()
        db.refresh(year)
        return year
    except Exception:
        db.rollback()
        raise


def update_academic_year(
    db: Session,
    year_id: UUID,
    school_id: UUID,
    data,
):
    year = get_academic_year(db, year_id, school_id)

    updates = data.model_dump(exclude_unset=True)

    start_date = updates.get("start_date", year.start_date)
    end_date = updates.get("end_date", year.end_date)

    if end_date <= start_date:
        raise HTTPException(
            status_code=400,
            detail="End date must be after start date",
        )

    if "start_date" in updates or "end_date" in updates:
        validate_no_overlap(
            db,
            school_id,
            start_date,
            end_date,
            exclude_id=year_id,
        )

    if updates.get("is_current") is True:
        db.query(AcademicYear).filter(
            AcademicYear.school_id == school_id,
            AcademicYear.id != year_id,
        ).update(
            {AcademicYear.is_current: False},
            synchronize_session=False,
        )

    for field, value in updates.items():
        setattr(year, field, value)

    try:
        db.commit()
        db.refresh(year)
        return year
    except Exception:
        db.rollback()
        raise


def set_current_academic_year(
    db: Session,
    year_id: UUID,
    school_id: UUID,
):
    year = get_academic_year(db, year_id, school_id)

    db.query(AcademicYear).filter(
        AcademicYear.school_id == school_id,
        AcademicYear.id != year_id,
    ).update(
        {AcademicYear.is_current: False},
        synchronize_session=False,
    )

    year.is_current = True

    try:
        db.commit()
        db.refresh(year)
        return year
    except Exception:
        db.rollback()
        raise
