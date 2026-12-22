
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_permission
from app.models import School

from app.modules.fees import service
from app.modules.fees.receipt_pdf import generate_payment_receipt_pdf
from app.modules.fees.schemas import (
    FeeCategoryCreate,
    FeeCategoryResponse,
    FeeStructureCreate,
    FeeStructureResponse,
    FeeStructureItemCreate,
    FeeStructureItemResponse,
    StudentInvoiceCreate,
    StudentInvoiceResponse,
    FeePaymentCreate,
    FeePaymentResponse,
    PaymentAllocationCreate,
    PaymentAllocationResponse,
    PaymentReceiptResponse,
    DailyCollectionsReport,
    TermCollectionsReport,
    OutstandingFeesReport,
    PaymentMethodSummaryReport,
)


router = APIRouter(
    prefix="/fees",
    tags=["Fees & Finance"],
)


# --------------------------------------------------
# FEE CATEGORIES
# --------------------------------------------------

@router.post(
    "/fee-categories",
    response_model=FeeCategoryResponse,
    status_code=201,
)
def create_fee_category(
    data: FeeCategoryCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.manage")),
):
    return service.create_fee_category(
        db=db,
        school_id=membership.school_id,
        data=data,
    )


@router.get(
    "/fee-categories",
    response_model=list[FeeCategoryResponse],
)
def list_fee_categories(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view")),
):
    return service.list_fee_categories(
        db=db,
        school_id=membership.school_id,
    )


# --------------------------------------------------
# FEE STRUCTURES
# --------------------------------------------------

@router.post(
    "/fee-structures",
    response_model=FeeStructureResponse,
    status_code=201,
)
def create_fee_structure(
    data: FeeStructureCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.manage")),
):
    return service.create_fee_structure(
        db=db,
        school_id=membership.school_id,
        data=data,
    )


@router.get(
    "/fee-structures",
    response_model=list[FeeStructureResponse],
)
def list_fee_structures(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view")),
):
    return service.list_fee_structures(
        db=db,
        school_id=membership.school_id,
    )


@router.post(
    "/fee-structures/{structure_id}/items",
    response_model=FeeStructureItemResponse,
    status_code=201,
)
def add_fee_structure_item(
    structure_id: UUID,
    data: FeeStructureItemCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.manage")),
):
    return service.add_fee_structure_item(
        db=db,
        school_id=membership.school_id,
        structure_id=structure_id,
        data=data,
    )


# --------------------------------------------------
# STUDENT INVOICES
# --------------------------------------------------

@router.post(
    "/invoices",
    response_model=StudentInvoiceResponse,
    status_code=201,
)
def generate_student_invoice(
    data: StudentInvoiceCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.manage")),
):
    return service.generate_student_invoice(
        db=db,
        school_id=membership.school_id,
        data=data,
    )


@router.get(
    "/invoices",
    response_model=list[StudentInvoiceResponse],
)
def list_student_invoices(
    student_id: UUID | None = Query(default=None),
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view")),
):
    return service.list_student_invoices(
        db=db,
        school_id=membership.school_id,
        student_id=student_id,
    )


@router.get("/invoices/{invoice_id}/balance")
def get_invoice_balance(
    invoice_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view")),
):
    return service.get_invoice_balance(
        db=db,
        school_id=membership.school_id,
        invoice_id=invoice_id,
    )


# --------------------------------------------------
# PAYMENTS
# --------------------------------------------------

@router.post(
    "/payments",
    response_model=FeePaymentResponse,
    status_code=201,
)
def record_fee_payment(
    data: FeePaymentCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.record_payment")),
):
    return service.record_fee_payment(
        db=db,
        school_id=membership.school_id,
        data=data,
        actor_user_id=getattr(membership, "user_id", None),
    )


@router.post(
    "/payments/allocate",
    response_model=PaymentAllocationResponse,
    status_code=201,
)
def allocate_payment(
    data: PaymentAllocationCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.allocate_payment")),
):
    return service.allocate_payment(
        db=db,
        school_id=membership.school_id,
        data=data,
        actor_user_id=getattr(membership, "user_id", None),
    )


# --------------------------------------------------
# STUDENT FEE BALANCES
# --------------------------------------------------

@router.get("/students/{student_id}/fee-balance")
def get_student_fee_balance(
    student_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view")),
):
    return service.get_student_fee_balance(
        db=db,
        school_id=membership.school_id,
        student_id=student_id,
    )


# --------------------------------------------------
# PAYMENT RECEIPTS
# --------------------------------------------------

@router.get(
    "/payments/{payment_id}/receipt",
    response_model=PaymentReceiptResponse,
)
def get_payment_receipt(
    payment_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view")),
):
    return service.get_payment_receipt(
        db=db,
        school_id=membership.school_id,
        payment_id=payment_id,
    )


@router.get(
    "/payments/{payment_id}/receipt/pdf",
    response_class=Response,
)
def download_payment_receipt(
    payment_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view")),
):
    receipt_data = service.get_payment_receipt(
        db=db,
        school_id=membership.school_id,
        payment_id=payment_id,
    )

    school = (
        db.query(School)
        .filter(
            School.id == membership.school_id,
        )
        .first()
    )

    if not school:
        raise HTTPException(
            status_code=404,
            detail="School not found",
        )

    pdf_bytes = generate_payment_receipt_pdf(
        school=school,
        receipt_data=receipt_data,
    )

    filename = (
        f"receipt-{receipt_data['payment'].receipt_number}.pdf"
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        },
    )


# --------------------------------------------------
# FINANCIAL REPORTS
# --------------------------------------------------

@router.get(
    "/reports/daily-collections",
    response_model=DailyCollectionsReport,
)
def daily_collections_report(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view_reports")),
):
    return service.get_daily_collections_report(
        db=db,
        school_id=membership.school_id,
        start_date=start_date,
        end_date=end_date,
    )


@router.get(
    "/reports/term-collections",
    response_model=TermCollectionsReport,
)
def term_collections_report(
    academic_year_id: UUID,
    term: str,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view_reports")),
):
    return service.get_term_collections_report(
        db=db,
        school_id=membership.school_id,
        academic_year_id=academic_year_id,
        term=term,
    )


@router.get(
    "/reports/outstanding-balances",
    response_model=OutstandingFeesReport,
)
def outstanding_fees_report(
    academic_year_id: UUID | None = None,
    term: str | None = None,
    classroom_id: UUID | None = None,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view_reports")),
):
    return service.get_outstanding_fees_report(
        db=db,
        school_id=membership.school_id,
        academic_year_id=academic_year_id,
        term=term,
        classroom_id=classroom_id,
    )


@router.get(
    "/reports/payment-method-summary",
    response_model=PaymentMethodSummaryReport,
)
def payment_method_summary_report(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("fees.view_reports")),
):
    try:
        return service.get_payment_method_summary(
            db=db,
            school_id=membership.school_id,
            start_date=start_date,
            end_date=end_date,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )
