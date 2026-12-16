
from datetime import date
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.modules.students.models import (
    Student,
    StudentEnrollment,
    StudentClassHistory,
)

from app.modules.academics.models import Classroom
from app.models.academic_year import AcademicYear


def get_student(db: Session, student_id: UUID, school_id: UUID):
    student = db.query(Student).filter(
        Student.id == student_id,
        Student.school_id == school_id,
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    return student


def create_student(db: Session, data, school_id: UUID):
    existing = db.query(Student).filter(
        Student.school_id == school_id,
        Student.admission_number == data.admission_number,
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Admission number already exists in this school",
        )

    student = Student(
        school_id=school_id,
        **data.model_dump(exclude_none=True),
    )

    db.add(student)

    try:
        db.commit()
        db.refresh(student)
        return student
    except Exception:
        db.rollback()
        raise


def list_students(
    db: Session,
    school_id: UUID,
    search: str | None = None,
    student_status: str | None = None,
):
    query = db.query(Student).filter(
        Student.school_id == school_id
    )

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            Student.first_name.ilike(term)
            | Student.last_name.ilike(term)
            | Student.admission_number.ilike(term)
        )

    if student_status:
        query = query.filter(Student.status == student_status)

    return query.order_by(Student.created_at.desc()).all()


def update_student(
    db: Session,
    student_id: UUID,
    school_id: UUID,
    data,
):
    student = get_student(db, student_id, school_id)

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(student, field, value)

    try:
        db.commit()
        db.refresh(student)
        return student
    except Exception:
        db.rollback()
        raise


def create_enrollment(
    db: Session,
    student_id: UUID,
    school_id: UUID,
    data,
):
    student = get_student(db, student_id, school_id)

    if student.status != "active":
        raise HTTPException(
            status_code=400,
            detail="Only active students can be enrolled",
        )

    academic_year = db.query(AcademicYear).filter(
        AcademicYear.id == data.academic_year_id,
        AcademicYear.school_id == school_id,
    ).first()

    if not academic_year:
        raise HTTPException(
            status_code=404,
            detail="Academic year not found",
        )

    existing = db.query(StudentEnrollment).filter(
        StudentEnrollment.school_id == school_id,
        StudentEnrollment.student_id == student_id,
        StudentEnrollment.academic_year_id == data.academic_year_id,
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Student is already enrolled for this academic year",
        )

    enrollment = StudentEnrollment(
        school_id=school_id,
        student_id=student_id,
        academic_year_id=data.academic_year_id,
        **(
            {"enrollment_date": data.enrollment_date}
            if data.enrollment_date else {}
        ),
    )

    db.add(enrollment)

    try:
        db.commit()
        db.refresh(enrollment)
        return enrollment
    except Exception:
        db.rollback()
        raise


def place_student_in_class(
    db: Session,
    student_id: UUID,
    school_id: UUID,
    data,
):
    student = get_student(db, student_id, school_id)

    enrollment = db.query(StudentEnrollment).filter(
        StudentEnrollment.id == data.enrollment_id,
        StudentEnrollment.student_id == student_id,
        StudentEnrollment.school_id == school_id,
        StudentEnrollment.status == "active",
    ).first()

    if not enrollment:
        raise HTTPException(
            status_code=404,
            detail="Active student enrollment not found",
        )

    classroom = db.query(Classroom).filter(
        Classroom.id == data.classroom_id,
        Classroom.school_id == school_id,
        Classroom.academic_year_id == enrollment.academic_year_id,
        Classroom.is_active.is_(True),
    ).first()

    if not classroom:
        raise HTTPException(
            status_code=404,
            detail="Classroom not found for this enrollment's academic year",
        )

    current_placement = db.query(StudentClassHistory).filter(
        StudentClassHistory.school_id == school_id,
        StudentClassHistory.student_id == student_id,
        StudentClassHistory.is_current.is_(True),
    ).first()

    if current_placement:
        if current_placement.classroom_id == classroom.id:
            raise HTTPException(
                status_code=409,
                detail="Student is already assigned to this classroom",
            )

        if data.start_date < current_placement.start_date:
            raise HTTPException(
                status_code=400,
                detail="New placement date cannot precede the current placement",
            )

        current_placement.end_date = data.start_date
        current_placement.is_current = False

    placement = StudentClassHistory(
        school_id=school_id,
        student_id=student_id,
        enrollment_id=enrollment.id,
        classroom_id=classroom.id,
        start_date=data.start_date,
        is_current=True,
    )

    db.add(placement)

    try:
        db.commit()
        db.refresh(placement)
        return placement
    except Exception:
        db.rollback()
        raise


def get_student_class_history(
    db: Session,
    student_id: UUID,
    school_id: UUID,
):
    get_student(db, student_id, school_id)

    return db.query(StudentClassHistory).filter(
        StudentClassHistory.student_id == student_id,
        StudentClassHistory.school_id == school_id,
    ).order_by(StudentClassHistory.start_date.desc()).all()


def get_student_enrollments(
    db: Session,
    student_id: UUID,
    school_id: UUID,
):
    get_student(db, student_id, school_id)

    return db.query(StudentEnrollment).filter(
        StudentEnrollment.student_id == student_id,
        StudentEnrollment.school_id == school_id,
    ).order_by(StudentEnrollment.created_at.desc()).all()
