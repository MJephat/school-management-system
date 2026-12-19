
from datetime import date
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.attendance.models import (
    AttendanceSession,
    StudentAttendance,
)
from app.modules.attendance.schemas import AttendanceSessionCreate
from app.modules.students.models import (
    Student,
    StudentEnrollment,
    StudentClassHistory,
)
from app.modules.academics.models import Classroom
from app.models.academic_year import AcademicYear


def create_attendance_session(
    db: Session,
    school_id: UUID,
    user_id: UUID,
    data: AttendanceSessionCreate,
):
    classroom = db.query(Classroom).filter(
        Classroom.id == data.classroom_id,
        Classroom.school_id == school_id,
    ).first()

    if not classroom:
        raise HTTPException(404, "Classroom not found")

    academic_year = db.query(AcademicYear).filter(
        AcademicYear.id == data.academic_year_id,
        AcademicYear.school_id == school_id,
    ).first()

    if not academic_year:
        raise HTTPException(404, "Academic year not found")

    if classroom.academic_year_id != academic_year.id:
        raise HTTPException(
            400,
            "Classroom does not belong to this academic year",
        )

    if not (
        academic_year.start_date
        <= data.attendance_date
        <= academic_year.end_date
    ):
        raise HTTPException(
            400,
            "Attendance date is outside the academic year",
        )

    if db.query(AttendanceSession).filter(
        AttendanceSession.school_id == school_id,
        AttendanceSession.classroom_id == classroom.id,
        AttendanceSession.attendance_date == data.attendance_date,
    ).first():
        raise HTTPException(
            409,
            "Attendance has already been recorded for this classroom and date",
        )

    session = AttendanceSession(
        school_id=school_id,
        classroom_id=classroom.id,
        academic_year_id=academic_year.id,
        attendance_date=data.attendance_date,
        recorded_by=user_id,
    )

    db.add(session)
    db.flush()

    seen_students = set()

    for record in data.records:
        if record.student_id in seen_students:
            raise HTTPException(
                400,
                f"Duplicate student in attendance: {record.student_id}",
            )

        seen_students.add(record.student_id)

        student = db.query(Student).filter(
            Student.id == record.student_id,
            Student.school_id == school_id,
        ).first()

        if not student:
            raise HTTPException(404, "Student not found")

        enrollment = db.query(StudentEnrollment).filter(
            StudentEnrollment.student_id == student.id,
            StudentEnrollment.school_id == school_id,
            StudentEnrollment.academic_year_id == academic_year.id,
            StudentEnrollment.status == "active",
        ).first()

        if not enrollment:
            raise HTTPException(
                400,
                f"Student {student.admission_number} has no active enrollment for this academic year",
            )

        history = db.query(StudentClassHistory).filter(
            StudentClassHistory.student_id == student.id,
            StudentClassHistory.school_id == school_id,
            StudentClassHistory.enrollment_id == enrollment.id,
            StudentClassHistory.classroom_id == classroom.id,
            StudentClassHistory.start_date <= data.attendance_date,
            (
                (StudentClassHistory.end_date.is_(None))
                | (StudentClassHistory.end_date >= data.attendance_date)
            ),
        ).first()

        if not history:
            raise HTTPException(
                400,
                f"Student {student.admission_number} was not assigned to this classroom on the attendance date",
            )

        attendance = StudentAttendance(
            school_id=school_id,
            session_id=session.id,
            student_id=student.id,
            enrollment_id=enrollment.id,
            class_history_id=history.id,
            status=record.status,
            remarks=record.remarks,
            marked_by=user_id,
        )

        db.add(attendance)

    try:
        db.commit()
        db.refresh(session)
        return session
    except Exception:
        db.rollback()
        raise


def get_attendance_session(
    db: Session,
    school_id: UUID,
    session_id: UUID,
):
    session = db.query(AttendanceSession).filter(
        AttendanceSession.id == session_id,
        AttendanceSession.school_id == school_id,
    ).first()

    if not session:
        raise HTTPException(404, "Attendance session not found")

    return session


def list_attendance_sessions(
    db: Session,
    school_id: UUID,
    classroom_id: UUID | None = None,
    attendance_date: date | None = None,
):
    query = db.query(AttendanceSession).filter(
        AttendanceSession.school_id == school_id,
    )

    if classroom_id:
        query = query.filter(
            AttendanceSession.classroom_id == classroom_id
        )

    if attendance_date:
        query = query.filter(
            AttendanceSession.attendance_date == attendance_date
        )

    return query.order_by(
        AttendanceSession.attendance_date.desc()
    ).all()


def list_session_records(
    db: Session,
    school_id: UUID,
    session_id: UUID,
):
    get_attendance_session(db, school_id, session_id)

    return db.query(StudentAttendance).filter(
        StudentAttendance.school_id == school_id,
        StudentAttendance.session_id == session_id,
    ).all()


def update_attendance_record(
    db: Session,
    school_id: UUID,
    session_id: UUID,
    attendance_id: UUID,
    status: str,
    remarks: str | None,
):
    session = get_attendance_session(db, school_id, session_id)

    if session.status == "locked":
        raise HTTPException(
            409,
            "Locked attendance cannot be modified",
        )

    record = db.query(StudentAttendance).filter(
        StudentAttendance.id == attendance_id,
        StudentAttendance.session_id == session_id,
        StudentAttendance.school_id == school_id,
    ).first()

    if not record:
        raise HTTPException(404, "Attendance record not found")

    record.status = status
    record.remarks = remarks

    db.commit()
    db.refresh(record)

    return record


def change_session_status(
    db: Session,
    school_id: UUID,
    session_id: UUID,
    new_status: str,
):
    session = get_attendance_session(db, school_id, session_id)

    allowed = {
        "open": ["submitted"],
        "submitted": ["open", "locked"],
        "locked": [],
    }

    if new_status not in allowed[session.status]:
        raise HTTPException(
            409,
            f"Cannot change attendance from {session.status} to {new_status}",
        )

    if new_status == "submitted":
        count = db.query(StudentAttendance).filter(
            StudentAttendance.session_id == session_id,
            StudentAttendance.school_id == school_id,
        ).count()

        if count == 0:
            raise HTTPException(
                400,
                "Cannot submit an empty attendance session",
            )

    session.status = new_status

    db.commit()
    db.refresh(session)

    return session
