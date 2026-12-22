import uuid
from datetime import datetime, timezone

from sqlalchemy import ( String, Boolean, DateTime, Enum, Index,)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

import enum


class SchoolStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class School(Base):
    __tablename__ = "schools"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    slug: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    phone: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    address: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    country: Mapped[str] = mapped_column(
        String(100),
        default="Kenya",
        nullable=False
    )

    timezone: Mapped[str] = mapped_column(
        String(50),
        default="Africa/Nairobi",
        nullable=False
    )

    status: Mapped[SchoolStatus] = mapped_column(
        Enum(SchoolStatus, name="school_status"),
        default=SchoolStatus.ACTIVE,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    memberships = relationship(
        "SchoolMembership",
        back_populates="school",
        cascade="all, delete-orphan"
    )

    academic_years = relationship(
        "AcademicYear",
        back_populates="school",
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_schools_status", "status"),
    )
