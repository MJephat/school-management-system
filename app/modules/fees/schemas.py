
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# -------------------------
# Fee Categories
# -------------------------

class FeeCategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    code: str = Field(min_length=2, max_length=30)
    description: str | None = None


class FeeCategoryResponse(BaseModel):
    id: UUID
    school_id: UUID
    name: str
    code: str
    description: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -------------------------
# Fee Structures
# -------------------------

class FeeStructureCreate(BaseModel):
    academic_year_id: UUID
    classroom_id: UUID
    name: str = Field(min_length=2, max_length=150)
    term: str = Field(min_length=2, max_length=30)


class FeeStructureResponse(BaseModel):
    id: UUID
    school_id: UUID
    academic_year_id: UUID
    classroom_id: UUID
    name: str
    term: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FeeStructureItemCreate(BaseModel):
    fee_category_id: UUID
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    description: str | None = None


class FeeStructureItemResponse(BaseModel):
    id: UUID
    school_id: UUID
    fee_structure_id: UUID
    fee_category_id: UUID
    amount: Decimal
    description: str | None

    model_config = ConfigDict(from_attributes=True)


# -------------------------
# Invoices
# -------------------------

class StudentInvoiceCreate(BaseModel):
    student_id: UUID
    enrollment_id: UUID
    fee_structure_id: UUID
    due_date: date | None = None


class StudentInvoiceResponse(BaseModel):
    id: UUID
    school_id: UUID
    student_id: UUID
    enrollment_id: UUID
    academic_year_id: UUID
    classroom_id: UUID
    fee_structure_id: UUID
    invoice_number: str
    total_amount: Decimal
    due_date: date | None
    status: str
    issued_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StudentInvoiceItemResponse(BaseModel):
    id: UUID
    school_id: UUID
    invoice_id: UUID
    fee_category_id: UUID
    description: str
    amount: Decimal

    model_config = ConfigDict(from_attributes=True)


# -------------------------
# Payments
# -------------------------

class FeePaymentCreate(BaseModel):
    student_id: UUID
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    payment_method: str
    transaction_reference: str | None = Field(default=None, max_length=150)
    payment_date: datetime | None = None
    notes: str | None = None


class FeePaymentResponse(BaseModel):
    id: UUID
    school_id: UUID
    student_id: UUID
    receipt_number: str
    amount: Decimal
    payment_method: str
    transaction_reference: str | None
    payment_date: datetime
    notes: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -------------------------
# Payment Allocation
# -------------------------

class PaymentAllocationCreate(BaseModel):
    payment_id: UUID
    invoice_id: UUID
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class PaymentAllocationResponse(BaseModel):
    id: UUID
    school_id: UUID
    payment_id: UUID
    invoice_id: UUID
    amount: Decimal
    allocated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PaymentReceiptAllocationResponse(BaseModel):
    invoice_id: UUID
    invoice_number: str
    amount: Decimal
    allocated_at: datetime


class PaymentReceiptResponse(BaseModel):
    payment: FeePaymentResponse
    student_name: str
    allocations: list[PaymentReceiptAllocationResponse]
    total_allocated: Decimal
    unallocated_amount: Decimal

class DailyCollectionBreakdown(BaseModel):
    payment_method: str
    payment_count: int
    total_amount: Decimal


class DailyCollectionDay(BaseModel):
    collection_date: date
    payment_count: int
    total_amount: Decimal
    payment_methods: list[DailyCollectionBreakdown]


class DailyCollectionsReport(BaseModel):
    start_date: date
    end_date: date
    total_collected: Decimal
    total_payments: int
    daily_collections: list[DailyCollectionDay]

class TermCollectionMethodBreakdown(BaseModel):
    payment_method: str
    payment_count: int
    total_amount: Decimal


class TermCollectionDay(BaseModel):
    collection_date: date
    payment_count: int
    total_amount: Decimal


class TermCollectionsReport(BaseModel):
    academic_year_id: UUID
    term: str
    total_collected: Decimal
    total_payments: int
    payment_methods: list[TermCollectionMethodBreakdown]
    daily_collections: list[TermCollectionDay]

class OutstandingInvoiceItem(BaseModel):
    invoice_id: UUID
    invoice_number: str
    student_id: UUID
    student_name: str
    admission_number: str
    classroom_id: UUID
    classroom_name: str
    academic_year_id: UUID
    term: str
    total_amount: Decimal
    amount_paid: Decimal
    outstanding_amount: Decimal
    due_date: date | None
    status: str


class OutstandingClassroomSummary(BaseModel):
    classroom_id: UUID
    classroom_name: str
    invoice_count: int
    student_count: int
    outstanding_amount: Decimal
    invoices: list[OutstandingInvoiceItem]


class OutstandingFeesReport(BaseModel):
    academic_year_id: UUID | None
    term: str | None
    classroom_id: UUID | None
    total_invoices: int
    total_students: int
    total_invoiced: Decimal
    total_paid: Decimal
    total_outstanding: Decimal
    classrooms: list[OutstandingClassroomSummary]


class PaymentMethodBreakdown(BaseModel):
    payment_method: str
    payment_count: int
    total_amount: Decimal
    percentage: Decimal


class PaymentMethodSummaryReport(BaseModel):
    start_date: date | None
    end_date: date | None
    total_payments: int
    total_collected: Decimal
    payment_methods: list[PaymentMethodBreakdown]