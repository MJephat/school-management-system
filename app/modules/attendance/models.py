
from uuid import uuid4

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class AttendanceSession(Base):
    __tablename__ = "attendance_sessions"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "classroom_id",
            "attendance_date",
            name="uq_attendance_session_class_date",
        ),
        CheckConstraint(
            "status IN ('open', 'submitted', 'locked')",
            name="ck_attendance_session_status",
        ),
        Index(
            "ix_attendance_session_school_date",
            "school_id",
            "attendance_date",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    academic_year_id = Column(
        UUID(as_uuid=True),
        ForeignKey("academic_years.id", ondelete="RESTRICT"),
        nullable=False,
    )

    classroom_id = Column(
        UUID(as_uuid=True),
        ForeignKey("classrooms.id", ondelete="RESTRICT"),
        nullable=False,
    )

    attendance_date = Column(Date, nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="open",
        server_default="open",
    )

    recorded_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )


class StudentAttendance(Base):
    __tablename__ = "student_attendance"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "session_id",
            "student_id",
            name="uq_attendance_session_student",
        ),
        CheckConstraint(
            "status IN ('present', 'absent', 'late', 'excused')",
            name="ck_student_attendance_status",
        ),
        Index(
            "ix_student_attendance_school_student",
            "school_id",
            "student_id",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("attendance_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )

    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False,
    )

    enrollment_id = Column(
        UUID(as_uuid=True),
        ForeignKey("student_enrollments.id", ondelete="RESTRICT"),
        nullable=False,
    )

    class_history_id = Column(
        UUID(as_uuid=True),
        ForeignKey("student_class_history.id", ondelete="RESTRICT"),
        nullable=False,
    )

    status = Column(
        String(20),
        nullable=False,
        default="present",
        server_default="present",
    )

    remarks = Column(String(500))

    marked_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    marked_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
