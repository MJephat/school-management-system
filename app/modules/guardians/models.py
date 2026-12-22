import uuid

from sqlalchemy import ( Column,String,Boolean, ForeignKey, DateTime, UniqueConstraint, Index, func,)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class Guardian(Base):
    __tablename__ = "guardians"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)

    email = Column(String(255), nullable=True)
    phone = Column(String(30), nullable=False)
    alternative_phone = Column(String(30), nullable=True)

    occupation = Column(String(150), nullable=True)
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
        Index("ix_guardians_school_phone", "school_id", "phone"),
    )


class StudentGuardian(Base):
    __tablename__ = "student_guardians"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
    )

    guardian_id = Column(
        UUID(as_uuid=True),
        ForeignKey("guardians.id", ondelete="CASCADE"),
        nullable=False,
    )

    relationship = Column(String(50), nullable=False)

    is_primary = Column(Boolean, default=False, nullable=False)
    is_emergency_contact = Column(Boolean, default=False, nullable=False)
    can_pickup = Column(Boolean, default=False, nullable=False)
    receives_notifications = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "student_id",
            "guardian_id",
            name="uq_student_guardian",
        ),
        Index(
            "ix_student_guardians_school_student",
            "school_id",
            "student_id",
        ),
    )
