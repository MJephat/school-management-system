
import uuid

from sqlalchemy import (
    Column,
    String,
    Boolean,
    Integer,
    DateTime,
    Time,
    ForeignKey,
    UniqueConstraint,
    Index,
    CheckConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class Timetable(Base):
    __tablename__ = "timetables"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    academic_year_id = Column(
        UUID(as_uuid=True),
        ForeignKey("academic_years.id", ondelete="CASCADE"),
        nullable=False,
    )

    classroom_id = Column(
        UUID(as_uuid=True),
        ForeignKey("classrooms.id", ondelete="CASCADE"),
        nullable=False,
    )

    name = Column(String(150), nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="DRAFT",
    )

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
            "academic_year_id",
            "classroom_id",
            name="uq_timetable_school_year_classroom",
        ),
        CheckConstraint(
            "status IN ('DRAFT', 'PUBLISHED', 'ARCHIVED')",
            name="ck_timetable_status",
        ),
    )


class Period(Base):
    __tablename__ = "periods"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name = Column(String(100), nullable=False)

    period_number = Column(Integer, nullable=False)

    start_time = Column(Time, nullable=False)

    end_time = Column(Time, nullable=False)

    period_type = Column(
        String(20),
        nullable=False,
        default="LESSON",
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
            "period_number",
            name="uq_period_school_number",
        ),
        CheckConstraint(
            "end_time > start_time",
            name="ck_period_valid_time",
        ),
        CheckConstraint(
            "period_type IN ('LESSON', 'BREAK', 'LUNCH', 'ASSEMBLY')",
            name="ck_period_type",
        ),
    )


class TimetableEntry(Base):
    __tablename__ = "timetable_entries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    timetable_id = Column(
        UUID(as_uuid=True),
        ForeignKey("timetables.id", ondelete="CASCADE"),
        nullable=False,
    )

    classroom_id = Column(
        UUID(as_uuid=True),
        ForeignKey("classrooms.id", ondelete="CASCADE"),
        nullable=False,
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

    period_id = Column(
        UUID(as_uuid=True),
        ForeignKey("periods.id", ondelete="RESTRICT"),
        nullable=False,
    )

    day_of_week = Column(String(10), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "timetable_id",
            "day_of_week",
            "period_id",
            name="uq_timetable_day_period",
        ),
        UniqueConstraint(
            "school_id",
            "day_of_week",
            "period_id",
            "teacher_id",
            name="uq_teacher_day_period",
        ),
        UniqueConstraint(
            "school_id",
            "day_of_week",
            "period_id",
            "classroom_id",
            name="uq_classroom_day_period",
        ),
        CheckConstraint(
            "day_of_week IN ('MONDAY', 'TUESDAY', 'WEDNESDAY', "
            "'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY')",
            name="ck_timetable_day",
        ),
        Index(
            "ix_timetable_entries_school_day",
            "school_id",
            "day_of_week",
        ),
    )
