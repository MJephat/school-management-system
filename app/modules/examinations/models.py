
from uuid import uuid4

from sqlalchemy import ( CheckConstraint, Column, Date, DateTime, ForeignKey, Index, Numeric, String, Text, UniqueConstraint, func, Boolean,)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class Examination(Base):
    __tablename__ = "examinations"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "academic_year_id",
            "name",
            name="uq_examination_school_year_name",
        ),
        CheckConstraint(
            "status IN ('draft', 'ongoing', 'completed', 'published')",
            name="ck_examination_status",
        ),
        CheckConstraint(
            "end_date >= start_date",
            name="ck_examination_dates",
        ),
        Index(
            "ix_examination_school_year",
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

    academic_year_id = Column(
        UUID(as_uuid=True),
        ForeignKey("academic_years.id", ondelete="RESTRICT"),
        nullable=False,
    )

    name = Column(String(150), nullable=False)

    exam_type = Column(
        String(50),
        nullable=False,
    )

    term = Column(String(50), nullable=False)

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="draft",
        server_default="draft",
    )

    description = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )


class AssessmentComponent(Base):
    __tablename__ = "assessment_components"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "examination_id",
            "classroom_id",
            "subject_id",
            "name",
            name="uq_assessment_component",
        ),
        CheckConstraint(
            "max_score > 0",
            name="ck_assessment_max_score",
        ),
        CheckConstraint(
            "weight >= 0 AND weight <= 100",
            name="ck_assessment_weight",
        ),
        Index(
            "ix_assessment_component_exam",
            "school_id",
            "examination_id",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    examination_id = Column(
        UUID(as_uuid=True),
        ForeignKey("examinations.id", ondelete="CASCADE"),
        nullable=False,
    )

    classroom_id = Column(
        UUID(as_uuid=True),
        ForeignKey("classrooms.id", ondelete="RESTRICT"),
        nullable=False,
    )

    subject_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subjects.id", ondelete="RESTRICT"),
        nullable=False,
    )

    name = Column(String(150), nullable=False)

    assessment_type = Column(
        String(50),
        nullable=False,
    )

    max_score = Column(Numeric(7, 2), nullable=False)

    weight = Column(
        Numeric(5, 2),
        nullable=False,
        default=100,
        server_default="100",
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class StudentMark(Base):
    __tablename__ = "student_marks"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "assessment_component_id",
            "student_id",
            name="uq_student_assessment_mark",
        ),
        CheckConstraint(
            "score >= 0",
            name="ck_student_mark_nonnegative",
        ),
        Index(
            "ix_student_marks_school_student",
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

    assessment_component_id = Column(
        UUID(as_uuid=True),
        ForeignKey("assessment_components.id", ondelete="CASCADE"),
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

    score = Column(Numeric(7, 2), nullable=False)

    remarks = Column(String(500))

    entered_by = Column(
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


class GradingScale(Base):
    __tablename__ = "grading_scales"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "name",
            name="uq_grading_scale_school_name",
        ),
        
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name = Column(String(100), nullable=False)

    curriculum = Column(
        String(20),
        nullable=False,
        default="BOTH",
        server_default="BOTH",
    )

    description = Column(Text)

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class GradeBand(Base):
    __tablename__ = "grade_bands"

    __table_args__ = (
        UniqueConstraint(
            "grading_scale_id",
            "grade",
            name="uq_grade_band_scale_grade",
        ),
        CheckConstraint(
            "minimum_score >= 0 AND maximum_score <= 100",
            name="ck_grade_band_score_range",
        ),
        CheckConstraint(
            "maximum_score >= minimum_score",
            name="ck_grade_band_range_order",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    grading_scale_id = Column(
        UUID(as_uuid=True),
        ForeignKey("grading_scales.id", ondelete="CASCADE"),
        nullable=False,
    )

    grade = Column(String(10), nullable=False)

    minimum_score = Column(Numeric(5, 2), nullable=False)

    maximum_score = Column(Numeric(5, 2), nullable=False)

    points = Column(Numeric(5, 2))

    remarks = Column(String(255))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
