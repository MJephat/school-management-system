
from uuid import uuid4
from sqlalchemy import JSON

from sqlalchemy import ( Boolean, CheckConstraint,  Column, Date, DateTime, ForeignKey, Index, Numeric, String, Text, UniqueConstraint, func, text,)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class FeeCategory(Base):
    __tablename__ = "fee_categories"

    __table_args__ = (
        UniqueConstraint(
            "school_id", "code",
            name="uq_fee_category_school_code",
        ),
        UniqueConstraint(
            "school_id", "name",
            name="uq_fee_category_school_name",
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
    description = Column(Text, nullable=True)

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class FeeStructure(Base):
    __tablename__ = "fee_structures"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "academic_year_id",
            "classroom_id",
            "term",
            "name",
            name="uq_fee_structure_school_year_class_term_name",
        ),
        Index(
            "ix_fee_structure_school_year_class",
            "school_id",
            "academic_year_id",
            "classroom_id",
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

    name = Column(String(150), nullable=False)
    term = Column(String(30), nullable=False)

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class FeeStructureItem(Base):
    __tablename__ = "fee_structure_items"

    __table_args__ = (
        UniqueConstraint(
            "fee_structure_id",
            "fee_category_id",
            name="uq_fee_structure_item_category",
        ),
        CheckConstraint(
            "amount > 0",
            name="ck_fee_structure_item_amount_positive",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    fee_structure_id = Column(
        UUID(as_uuid=True),
        ForeignKey("fee_structures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    fee_category_id = Column(
        UUID(as_uuid=True),
        ForeignKey("fee_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )

    amount = Column(Numeric(12, 2), nullable=False)
    description = Column(String(255), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class StudentInvoice(Base):
    __tablename__ = "student_invoices"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "invoice_number",
            name="uq_student_invoice_school_number",
        ),
        UniqueConstraint(
            "school_id",
            "student_id",
            "fee_structure_id",
            name="uq_student_invoice_student_structure",
        ),
        CheckConstraint(
            "total_amount > 0",
            name="ck_student_invoice_total_positive",
        ),
        CheckConstraint(
            "status IN ('unpaid', 'partially_paid', 'paid', 'void')",
            name="ck_student_invoice_status",
        ),
        Index(
            "ix_student_invoice_school_student",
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

    fee_structure_id = Column(
        UUID(as_uuid=True),
        ForeignKey("fee_structures.id", ondelete="RESTRICT"),
        nullable=False,
    )

    invoice_number = Column(String(50), nullable=False)

    total_amount = Column(Numeric(12, 2), nullable=False)

    due_date = Column(Date, nullable=True)

    status = Column(
        String(30),
        nullable=False,
        default="unpaid",
        server_default="unpaid",
    )

    issued_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class StudentInvoiceItem(Base):
    __tablename__ = "student_invoice_items"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_student_invoice_item_amount_positive",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    invoice_id = Column(
        UUID(as_uuid=True),
        ForeignKey("student_invoices.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    fee_category_id = Column(
        UUID(as_uuid=True),
        ForeignKey("fee_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )

    description = Column(String(255), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)


class FeePayment(Base):
    __tablename__ = "fee_payments"

    __table_args__ = (
        UniqueConstraint(
            "school_id",
            "receipt_number",
            name="uq_fee_payment_school_receipt",
        ),
        CheckConstraint(
            "amount > 0",
            name="ck_fee_payment_amount_positive",
        ),
        CheckConstraint(
            "payment_method IN ('cash', 'mpesa', 'bank', 'cheque', 'other')",
            name="ck_fee_payment_method",
        ),
        Index(
            "ix_fee_payment_school_student",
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

    student_id = Column(
        UUID(as_uuid=True),
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False,
    )

    receipt_number = Column(String(50), nullable=False)

    amount = Column(Numeric(12, 2), nullable=False)

    payment_method = Column(String(30), nullable=False)

    transaction_reference = Column(String(150), nullable=True)

    payment_date = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class PaymentAllocation(Base):
    __tablename__ = "payment_allocations"

    __table_args__ = (
        # UniqueConstraint(
        #     "payment_id",
        #     "invoice_id",
        #     name="uq_payment_allocation_payment_invoice",
        # ),
        CheckConstraint(
            "amount > 0",
            name="ck_payment_allocation_amount_positive",
        ),
        Index(
            "ix_payment_allocation_school_invoice",
            "school_id",
            "invoice_id",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    payment_id = Column(
        UUID(as_uuid=True),
        ForeignKey("fee_payments.id", ondelete="RESTRICT"),
        nullable=False,
    )

    invoice_id = Column(
        UUID(as_uuid=True),
        ForeignKey("student_invoices.id", ondelete="RESTRICT"),
        nullable=False,
    )

    amount = Column(Numeric(12, 2), nullable=False)

    allocated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )




class FeeAuditLog(Base):
    __tablename__ = "fee_audit_logs"

    __table_args__ = (
        Index(
            "ix_fee_audit_school_entity",
            "school_id",
            "entity_type",
            "entity_id",
        ),
        Index(
            "ix_fee_audit_school_created",
            "school_id",
            "created_at",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    school_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # User who performed the financial operation.
    actor_user_id = Column(UUID(as_uuid=True), nullable=True)

    action = Column(String(50), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(UUID(as_uuid=True), nullable=False)

    description = Column(Text, nullable=True)

    old_values = Column(JSON, nullable=True)
    new_values = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
