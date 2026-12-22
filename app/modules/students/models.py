from uuid import uuid4

from sqlalchemy import (Boolean, CheckConstraint, Column, Date,  DateTime, ForeignKey, Index, text, String, UniqueConstraint, func,)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base

# student table
class Student(Base):
    __tablename__ = "students"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "admission_number",
            name="uq_student_school_admission_number",
        ),
        Index("ix_student_school_name", "school_id", "last_name", "first_name"),
        CheckConstraint(
            "status IN ('active', 'inactive', 'graduated', 'transferred', 'withdrawn')",
            name="ck_student_status",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    admission_number = Column(String(50), nullable=False)

    first_name = Column(String(100), nullable=False)
    middle_name = Column(String(100))
    last_name = Column(String(100), nullable=False)

    gender = Column(String(30))
    date_of_birth = Column(Date)

    email = Column(String(255))
    phone = Column(String(30))
    address = Column(String(500))

    admission_date = Column(
        Date,
        nullable=False,
        server_default=func.current_date(),
    )

    status = Column(
        String(20),
        nullable=False,
        default="active",
        server_default="active",
    )

    photo_url = Column(String(500))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )


# student enrollment table
class StudentEnrollment(Base):
    __tablename__ = "student_enrollments"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "student_id",
            "academic_year_id",
            name="uq_student_academic_year_enrollment",
        ),
        CheckConstraint(
            "status IN ('active', 'completed', 'withdrawn', 'suspended')",
            name="ck_student_enrollment_status",
        ),
        Index(
            "ix_enrollment_school_year",
            "school_id",
            "academic_year_id",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False,
    )

    academic_year_id = Column(
        UUID(as_uuid=True),
        ForeignKey("academic_years.id", ondelete="RESTRICT"),
        nullable=False,
    )

    enrollment_date = Column(
        Date,
        nullable=False,
        server_default=func.current_date(),
    )

    status = Column(
        String(20),
        nullable=False,
        default="active",
        server_default="active",
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

# student class history table
class StudentClassHistory(Base):
    __tablename__ = "student_class_history"

    __table_args__ = (
        CheckConstraint(
            "end_date IS NULL OR end_date >= start_date",
            name="ck_student_class_dates",
        ),
        Index(
            "ix_student_class_history",
            "school_id",
            "student_id",
            "start_date",
        ),
        Index(
            "uq_student_current_class",
            "school_id",
            "student_id",
            unique=True,
            postgresql_where=text("is_current = true"),
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False,
    )

    enrollment_id = Column(
        UUID(as_uuid=True),
        ForeignKey("student_enrollments.id", ondelete="CASCADE"),
        nullable=False,
    )

    classroom_id = Column(
        UUID(as_uuid=True),
        ForeignKey("classrooms.id", ondelete="RESTRICT"),
        nullable=False,
    )

    start_date = Column(Date, nullable=False)

    end_date = Column(Date)

    is_current = Column(Boolean, nullable=False, default=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
