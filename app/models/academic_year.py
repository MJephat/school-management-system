import uuid
from datetime import date, datetime, timezone
from sqlalchemy import ( String, Date, Boolean, DateTime, ForeignKey, UniqueConstraint, CheckConstraint, Index, text)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AcademicYear(Base):
    __tablename__ = "academic_years"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    school_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    is_current: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    school = relationship(
        "School",
        back_populates="academic_years"
    )

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "name",
            name="uq_school_academic_year"
        ),
        CheckConstraint(
            "end_date > start_date",
            name="ck_academic_year_dates"
        ),
        Index(
            "uq_current_academic_year_per_school",
            "school_id",
            unique=True,
            postgresql_where=text("is_current = true")
        ),
    )
