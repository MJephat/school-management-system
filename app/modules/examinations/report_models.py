from uuid import uuid4

from sqlalchemy import ( CheckConstraint, Column, DateTime, ForeignKey, Index, Integer, Numeric, String, UniqueConstraint, func,)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class StudentReportCard(Base):
    __tablename__ = "student_report_cards"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "examination_id",
            "student_id",
            name="uq_report_card_exam_student",
        ),
        CheckConstraint(
            "status IN ('draft', 'published')",
            name="ck_report_card_status",
        ),
        CheckConstraint(
            "total_score IS NULL OR total_score >= 0",
            name="ck_report_card_total_score",
        ),
        CheckConstraint(
            "average_score IS NULL OR average_score BETWEEN 0 AND 100",
            name="ck_report_card_average_score",
        ),
        Index(
            "ix_report_card_school_exam",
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

    classroom_id = Column(
        UUID(as_uuid=True),
        ForeignKey("classrooms.id", ondelete="RESTRICT"),
        nullable=False,
    )

    total_score = Column(Numeric(8, 2), nullable=True)
    average_score = Column(Numeric(6, 2), nullable=True)

    overall_grade = Column(String(20), nullable=True)
    aggregate_points = Column(Numeric(8, 2), nullable=True)

    position = Column(Integer, nullable=True)

    status = Column(
        String(20),
        nullable=False,
        default="draft",
        server_default="draft",
    )

    generated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    published_at = Column(DateTime(timezone=True), nullable=True)


class ReportCardSubjectResult(Base):
    __tablename__ = "report_card_subject_results"

    __table_args__ = (
        UniqueConstraint(
            "report_card_id",
            "subject_id",
            name="uq_report_card_subject",
        ),
        CheckConstraint(
            "total_score BETWEEN 0 AND 100",
            name="ck_subject_result_score",
        ),
        Index(
            "ix_report_subject_school",
            "school_id",
            "report_card_id",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    report_card_id = Column(
        UUID(as_uuid=True),
        ForeignKey("student_report_cards.id", ondelete="CASCADE"),
        nullable=False,
    )

    subject_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subjects.id", ondelete="RESTRICT"),
        nullable=False,
    )

    subject_name = Column(String(150), nullable=False)

    total_score = Column(Numeric(6, 2), nullable=False)

    grade = Column(String(20), nullable=True)
    points = Column(Numeric(5, 2), nullable=True)
    remarks = Column(String(255), nullable=True)


class ReportCardComponentResult(Base):
    __tablename__ = "report_card_component_results"

    __table_args__ = (
        CheckConstraint(
            "score >= 0",
            name="ck_report_component_score",
        ),
        CheckConstraint(
            "max_score > 0",
            name="ck_report_component_max_score",
        ),
        CheckConstraint(
            "weight BETWEEN 0 AND 100",
            name="ck_report_component_weight",
        ),
        CheckConstraint(
            "weighted_contribution >= 0",
            name="ck_report_component_contribution",
        ),
        Index(
            "ix_report_component_subject",
            "subject_result_id",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    subject_result_id = Column(
        UUID(as_uuid=True),
        ForeignKey(
            "report_card_subject_results.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    assessment_component_id = Column(
        UUID(as_uuid=True),
        ForeignKey("assessment_components.id", ondelete="RESTRICT"),
        nullable=False,
    )

    component_name = Column(String(150), nullable=False)

    score = Column(Numeric(7, 2), nullable=False)
    max_score = Column(Numeric(7, 2), nullable=False)
    weight = Column(Numeric(5, 2), nullable=False)

    weighted_contribution = Column(Numeric(7, 2), nullable=False)
