from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.timetable.models import (
    Timetable,
    Period,
    TimetableEntry,
)

from app.modules.academics.models import (
    Classroom,
    Subject,
    ClassSubject,
)

from app.models.academic_year import AcademicYear
from app.modules.staff.models import (
    StaffMember,
    TeacherProfile,
    TeacherSubject,
)


DAYS = {
    "MONDAY", "TUESDAY", "WEDNESDAY",
    "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY",
}


def create_period(db: Session, school_id: UUID, data):
    overlapping = db.scalar(
        select(Period).where(
            Period.school_id == school_id,
            Period.is_active.is_(True),
            Period.start_time < data.end_time,
            Period.end_time > data.start_time,
        )
    )

    if overlapping:
        raise HTTPException(
            409,
            f"Period overlaps with existing period: {overlapping.name}",
        )

    period = Period(
        school_id=school_id,
        **data.model_dump(),
    )

    db.add(period)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "A period with this number already exists",
        )

    db.refresh(period)
    return period


def list_periods(db: Session, school_id: UUID):
    return db.scalars(
        select(Period)
        .where(
            Period.school_id == school_id,
            Period.is_active.is_(True),
        )
        .order_by(Period.period_number)
    ).all()


def create_timetable(db: Session, school_id: UUID, data):
    academic_year = db.scalar(
        select(AcademicYear).where(
            AcademicYear.id == data.academic_year_id,
            AcademicYear.school_id == school_id,
        )
    )

    if not academic_year:
        raise HTTPException(404, "Academic year not found")

    classroom = db.scalar(
        select(Classroom).where(
            Classroom.id == data.classroom_id,
            Classroom.school_id == school_id,
            Classroom.academic_year_id == data.academic_year_id,
            Classroom.is_active.is_(True),
        )
    )

    if not classroom:
        raise HTTPException(
            404,
            "Active classroom not found for this academic year",
        )

    timetable = Timetable(
        school_id=school_id,
        academic_year_id=data.academic_year_id,
        classroom_id=data.classroom_id,
        name=data.name,
    )

    db.add(timetable)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "A timetable already exists for this classroom and academic year",
        )

    db.refresh(timetable)
    return timetable


def list_timetables(db: Session, school_id: UUID):
    return db.scalars(
        select(Timetable)
        .where(
            Timetable.school_id == school_id,
            Timetable.is_active.is_(True),
        )
        .order_by(Timetable.created_at.desc())
    ).all()


def get_timetable(db: Session, school_id: UUID, timetable_id: UUID):
    timetable = db.scalar(
        select(Timetable).where(
            Timetable.id == timetable_id,
            Timetable.school_id == school_id,
            Timetable.is_active.is_(True),
        )
    )

    if not timetable:
        raise HTTPException(404, "Timetable not found")

    return timetable


def add_timetable_entry(
    db: Session,
    school_id: UUID,
    timetable_id: UUID,
    data,
):
    timetable = get_timetable(db, school_id, timetable_id)

    if timetable.status != "DRAFT":
        raise HTTPException(
            409,
            "Only draft timetables can be changed",
        )

    classroom = db.scalar(
        select(Classroom).where(
            Classroom.id == timetable.classroom_id,
            Classroom.school_id == school_id,
        )
    )

    period = db.scalar(
        select(Period).where(
            Period.id == data.period_id,
            Period.school_id == school_id,
            Period.is_active.is_(True),
        )
    )

    if not period:
        raise HTTPException(404, "Period not found")

    if period.period_type != "LESSON":
        raise HTTPException(
            400,
            "Lessons can only be scheduled in LESSON periods",
        )

    teacher = db.scalar(
        select(TeacherProfile).where(
            TeacherProfile.id == data.teacher_id,
            TeacherProfile.school_id == school_id,
        )
    )

    if not teacher:
        raise HTTPException(404, "Teacher profile not found")

    staff = db.scalar(
        select(StaffMember).where(
            StaffMember.id == teacher.staff_id,
            StaffMember.school_id == school_id,
            StaffMember.is_active.is_(True),
            StaffMember.status == "ACTIVE",
            StaffMember.staff_category == "TEACHING",
        )
    )

    if not staff:
        raise HTTPException(
            400,
            "Teacher is not an active teaching staff member",
        )

    subject = db.scalar(
        select(Subject).where(
            Subject.id == data.subject_id,
            Subject.school_id == school_id,
            Subject.is_active.is_(True),
        )
    )

    if not subject:
        raise HTTPException(404, "Subject not found")

    teacher_assignment = db.scalar(
        select(TeacherSubject).where(
            TeacherSubject.school_id == school_id,
            TeacherSubject.teacher_id == teacher.id,
            TeacherSubject.subject_id == subject.id,
            TeacherSubject.is_active.is_(True),
        )
    )

    if not teacher_assignment:
        raise HTTPException(
            400,
            "This teacher has not been assigned to this subject",
        )

    class_subject = db.scalar(
        select(ClassSubject).where(
            ClassSubject.school_id == school_id,
            ClassSubject.classroom_id == classroom.id,
            ClassSubject.subject_id == subject.id,
        )
    )

    if not class_subject:
        raise HTTPException(
            400,
            "This subject has not been assigned to the classroom",
        )

    entry = TimetableEntry(
        school_id=school_id,
        timetable_id=timetable.id,
        classroom_id=classroom.id,
        teacher_id=teacher.id,
        subject_id=subject.id,
        period_id=period.id,
        day_of_week=data.day_of_week,
    )

    db.add(entry)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "Scheduling conflict: this class, teacher or classroom "
            "already has a lesson at that time",
        )

    db.refresh(entry)
    return entry


def list_timetable_entries(
    db: Session,
    school_id: UUID,
    timetable_id: UUID,
):
    timetable = get_timetable(db, school_id, timetable_id)

    return db.scalars(
        select(TimetableEntry)
        .where(
            TimetableEntry.school_id == school_id,
            TimetableEntry.timetable_id == timetable.id,
        )
        .order_by(
            TimetableEntry.day_of_week,
            TimetableEntry.period_id,
        )
    ).all()


def publish_timetable(
    db: Session,
    school_id: UUID,
    timetable_id: UUID,
):
    timetable = get_timetable(db, school_id, timetable_id)

    if timetable.status != "DRAFT":
        raise HTTPException(
            409,
            "Only draft timetables can be published",
        )

    entries = db.scalar(
        select(TimetableEntry.id).where(
            TimetableEntry.school_id == school_id,
            TimetableEntry.timetable_id == timetable.id,
        ).limit(1)
    )

    if not entries:
        raise HTTPException(
            400,
            "Cannot publish an empty timetable",
        )

    timetable.status = "PUBLISHED"

    db.commit()
    db.refresh(timetable)
    return timetable


def archive_timetable(
    db: Session,
    school_id: UUID,
    timetable_id: UUID,
):
    timetable = get_timetable(db, school_id, timetable_id)

    timetable.status = "ARCHIVED"
    timetable.is_active = False

    db.commit()
    db.refresh(timetable)
    return timetable


def delete_timetable_entry(
    db: Session,
    school_id: UUID,
    timetable_id: UUID,
    entry_id: UUID,
):
    timetable = get_timetable(db, school_id, timetable_id)

    if timetable.status != "DRAFT":
        raise HTTPException(
            409,
            "Only draft timetables can be modified",
        )

    entry = db.scalar(
        select(TimetableEntry).where(
            TimetableEntry.id == entry_id,
            TimetableEntry.school_id == school_id,
            TimetableEntry.timetable_id == timetable.id,
        )
    )

    if not entry:
        raise HTTPException(404, "Timetable entry not found")

    db.delete(entry)
    db.commit()

    return {"message": "Timetable lesson removed successfully"}
