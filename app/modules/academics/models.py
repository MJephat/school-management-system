from uuid import uuid4
from sqlalchemy import ( Boolean, CheckConstraint, Column, Date, DateTime, ForeignKey, Index, String, Integer, UniqueConstraint, func,)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class GradeLevel(Base):
    __tablename__ = "grade_levels"

    __table_args__ = (
        UniqueConstraint("school_id", "code", name="uq_grade_level_school_code"),
        CheckConstraint(
            "curriculum IN ('8-4-4', 'CBC')",
            name="ck_grade_level_curriculum",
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
    code = Column(String(30), nullable=False)
    curriculum = Column(String(10), nullable=False)
    level_order = Column(Integer, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Stream(Base):
    __tablename__ = "streams"

    __table_args__ = (
        UniqueConstraint("school_id", "name", name="uq_stream_school_name"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name = Column(String(100), nullable=False)
    description = Column(String(255))
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Department(Base):
    __tablename__ = "departments"

    __table_args__ = (
        UniqueConstraint("school_id", "code", name="uq_department_school_code"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name = Column(String(100), nullable=False)
    code = Column(String(30), nullable=False)
    description = Column(String(255))
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Pathway(Base):
    __tablename__ = "pathways"

    __table_args__ = (
        UniqueConstraint("school_id", "code", name="uq_pathway_school_code"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name = Column(String(120), nullable=False)
    code = Column(String(30), nullable=False)
    description = Column(String(500))
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Subject(Base):
    __tablename__ = "subjects"

    __table_args__ = (
        UniqueConstraint("school_id", "code", name="uq_subject_school_code"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    department_id = Column(
        UUID(as_uuid=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
    )

    name = Column(String(120), nullable=False)
    code = Column(String(30), nullable=False)
    description = Column(String(500))
    is_compulsory = Column(Boolean, nullable=False, default=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Classroom(Base):
    __tablename__ = "classrooms"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "academic_year_id",
            "grade_level_id",
            "stream_id",
            name="uq_classroom_year_grade_stream",
        ),
        CheckConstraint("capacity >= 0", name="ck_classroom_capacity"),
        Index("ix_classroom_school_year", "school_id", "academic_year_id"),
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
    grade_level_id = Column(
        UUID(as_uuid=True),
        ForeignKey("grade_levels.id", ondelete="RESTRICT"),
        nullable=False,
    )
    stream_id = Column(
        UUID(as_uuid=True),
        ForeignKey("streams.id", ondelete="RESTRICT"),
        nullable=True,
    )

    name = Column(String(120), nullable=False)
    capacity = Column(Integer, nullable=False, default=40)
    room_number = Column(String(30))
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ClassSubject(Base):
    __tablename__ = "class_subjects"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "classroom_id",
            "subject_id",
            name="uq_class_subject",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    classroom_id = Column(
        UUID(as_uuid=True),
        ForeignKey("classrooms.id", ondelete="CASCADE"),
        nullable=False,
    )
    subject_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subjects.id", ondelete="RESTRICT"),
        nullable=False,
    )

    is_compulsory = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SubjectCombination(Base):
    __tablename__ = "subject_combinations"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "pathway_id",
            "code",
            name="uq_subject_combination_code",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    pathway_id = Column(
        UUID(as_uuid=True),
        ForeignKey("pathways.id", ondelete="CASCADE"),
        nullable=False,
    )

    name = Column(String(150), nullable=False)
    code = Column(String(30), nullable=False)
    description = Column(String(500))
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CombinationSubject(Base):
    __tablename__ = "combination_subjects"

    __table_args__ = (
        UniqueConstraint(
            "combination_id",
            "subject_id",
            name="uq_combination_subject",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    combination_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subject_combinations.id", ondelete="CASCADE"),
        nullable=False,
    )
    subject_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subjects.id", ondelete="RESTRICT"),
        nullable=False,
    )
