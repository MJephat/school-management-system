import uuid
from sqlalchemy import (Column, String, Boolean, Date, DateTime, ForeignKey, UniqueConstraint, Index, func,)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class StaffMember(Base):
    __tablename__ = "staff_members"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    department_id = Column(
        UUID(as_uuid=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
    )

    staff_number = Column(String(50), nullable=False)

    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)

    email = Column(String(255), nullable=True)
    phone = Column(String(30), nullable=False)

    gender = Column(String(20), nullable=True)
    date_of_birth = Column(Date, nullable=True)

    staff_category = Column(
        String(30),
        nullable=False,
        default="TEACHING",
    )

    job_title = Column(String(150), nullable=False)

    employment_type = Column(
        String(30),
        nullable=False,
        default="PERMANENT",
    )

    employment_date = Column(Date, nullable=False)

    termination_date = Column(Date, nullable=True)

    status = Column(
        String(30),
        nullable=False,
        default="ACTIVE",
    )

    address = Column(String(255), nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "staff_number",
            name="uq_staff_school_number",
        ),
        Index(
            "ix_staff_school_name",
            "school_id",
            "last_name",
            "first_name",
        ),
    )


class TeacherProfile(Base):
    __tablename__ = "teacher_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    staff_id = Column(
        UUID(as_uuid=True),
        ForeignKey("staff_members.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    tsc_number = Column(String(50), nullable=True)

    highest_qualification = Column(String(150), nullable=True)

    specialization = Column(String(255), nullable=True)

    years_of_experience = Column(String(20), nullable=True)

    is_class_teacher = Column(Boolean, default=False, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "tsc_number",
            name="uq_teacher_school_tsc",
        ),
    )


class TeacherSubject(Base):
    __tablename__ = "teacher_subjects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    teacher_id = Column(
        UUID(as_uuid=True),
        ForeignKey("teacher_profiles.id", ondelete="CASCADE"),
        nullable=False,
    )

    subject_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
    )

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "teacher_id",
            "subject_id",
            name="uq_teacher_subject",
        ),
        Index(
            "ix_teacher_subject_school",
            "school_id",
            "teacher_id",
        ),
    )
