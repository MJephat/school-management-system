
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.modules.fees.models import ( FeeCategory, FeeStructure, FeeStructureItem, StudentInvoice, StudentInvoiceItem, FeePayment, PaymentAllocation, FeeAuditLog, StudentInvoice)

from app.modules.students.models import Student
from app.modules.students.models import StudentEnrollment


# -------------------------
# Helpers
# -------------------------

def write_fee_audit_log(
    db: Session,
    school_id,
    actor_user_id,
    action: str,
    entity_type: str,
    entity_id,
    description: str | None = None,
    old_values: dict | None = None,
    new_values: dict | None = None,
):
    audit_log = FeeAuditLog(
        school_id=school_id,
        actor_user_id=actor_user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        description=description,
        old_values=old_values,
        new_values=new_values,
    )

    db.add(audit_log)

def generate_reference(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:12].upper()}"


def get_fee_category(
    db: Session,
    school_id,
    category_id,
):
    category = db.query(FeeCategory).filter(
        FeeCategory.id == category_id,
        FeeCategory.school_id == school_id,
        FeeCategory.is_active.is_(True),
    ).first()

    if not category:
        raise HTTPException(404, "Fee category not found")

    return category


def get_fee_structure(
    db: Session,
    school_id,
    structure_id,
):
    structure = db.query(FeeStructure).filter(
        FeeStructure.id == structure_id,
        FeeStructure.school_id == school_id,
        FeeStructure.is_active.is_(True),
    ).first()

    if not structure:
        raise HTTPException(404, "Fee structure not found")

    return structure


def get_invoice(
    db: Session,
    school_id,
    invoice_id,
    lock: bool = False,
):
    query = db.query(StudentInvoice).filter(
        StudentInvoice.id == invoice_id,
        StudentInvoice.school_id == school_id,
    )

    if lock:
        query = query.with_for_update()

    invoice = query.first()

    if not invoice:
        raise HTTPException(404, "Invoice not found")

    return invoice


def get_payment(
    db: Session,
    school_id,
    payment_id,
    lock: bool = False,
):
    query = db.query(FeePayment).filter(
        FeePayment.id == payment_id,
        FeePayment.school_id == school_id,
    )

    if lock:
        query = query.with_for_update()

    payment = query.first()

    if not payment:
        raise HTTPException(404, "Payment not found")

    return payment


def get_invoice_allocated_amount(
    db: Session,
    school_id,
    invoice_id,
):
    amount = db.query(
        func.coalesce(func.sum(PaymentAllocation.amount), 0)
    ).filter(
        PaymentAllocation.school_id == school_id,
        PaymentAllocation.invoice_id == invoice_id,
    ).scalar()

    return Decimal(str(amount or 0))


def get_payment_allocated_amount(
    db: Session,
    school_id,
    payment_id,
):
    amount = db.query(
        func.coalesce(func.sum(PaymentAllocation.amount), 0)
    ).filter(
        PaymentAllocation.school_id == school_id,
        PaymentAllocation.payment_id == payment_id,
    ).scalar()

    return Decimal(str(amount or 0))


def update_invoice_status(
    db: Session,
    school_id,
    invoice: StudentInvoice,
):
    allocated = get_invoice_allocated_amount(
        db,
        school_id,
        invoice.id,
    )

    if allocated <= 0:
        invoice.status = "unpaid"
    elif allocated < invoice.total_amount:
        invoice.status = "partially_paid"
    else:
        invoice.status = "paid"

    return invoice


# -------------------------
# Fee Categories
# -------------------------

def create_fee_category(
    db: Session,
    school_id,
    data,
):
    existing = db.query(FeeCategory).filter(
        FeeCategory.school_id == school_id,
        (FeeCategory.code == data.code)
        | (FeeCategory.name == data.name),
    ).first()

    if existing:
        raise HTTPException(
            409,
            "A fee category with this name or code already exists",
        )

    category = FeeCategory(
        school_id=school_id,
        name=data.name,
        code=data.code,
        description=data.description,
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return category


def list_fee_categories(
    db: Session,
    school_id,
):
    return db.query(FeeCategory).filter(
        FeeCategory.school_id == school_id,
    ).order_by(FeeCategory.name).all()


# -------------------------
# Fee Structures
# -------------------------

def create_fee_structure(
    db: Session,
    school_id,
    data,
):
    structure = FeeStructure(
        school_id=school_id,
        academic_year_id=data.academic_year_id,
        classroom_id=data.classroom_id,
        name=data.name,
        term=data.term,
    )

    db.add(structure)

    try:
        db.commit()
        db.refresh(structure)
    except Exception:
        db.rollback()
        raise

    return structure


def add_fee_structure_item(
    db: Session,
    school_id,
    structure_id,
    data,
):
    structure = get_fee_structure(
        db, school_id, structure_id
    )

    category = get_fee_category(
        db, school_id, data.fee_category_id
    )

    existing = db.query(FeeStructureItem).filter(
        FeeStructureItem.school_id == school_id,
        FeeStructureItem.fee_structure_id == structure.id,
        FeeStructureItem.fee_category_id == category.id,
    ).first()

    if existing:
        raise HTTPException(
            409,
            "This category already exists in the fee structure",
        )

    item = FeeStructureItem(
        school_id=school_id,
        fee_structure_id=structure.id,
        fee_category_id=category.id,
        amount=data.amount,
        description=data.description or category.name,
    )

    db.add(item)

    try:
        db.commit()
        db.refresh(item)
    except Exception:
        db.rollback()
        raise

    return item


def list_fee_structures(
    db: Session,
    school_id,
):
    return db.query(FeeStructure).filter(
        FeeStructure.school_id == school_id,
    ).order_by(
        FeeStructure.created_at.desc()
    ).all()


# -------------------------
# Invoice Generation
# -------------------------

def generate_student_invoice(
    db: Session,
    school_id,
    data,
):
    structure = get_fee_structure(
        db, school_id, data.fee_structure_id
    )

    student = db.query(Student).filter(
        Student.id == data.student_id,
        Student.school_id == school_id,
        Student.status == "active",
    ).first()

    if not student:
        raise HTTPException(404, "Active student not found")

    enrollment = db.query(StudentEnrollment).filter(
        StudentEnrollment.id == data.enrollment_id,
        StudentEnrollment.school_id == school_id,
        StudentEnrollment.student_id == student.id,
        StudentEnrollment.academic_year_id == structure.academic_year_id,
        StudentEnrollment.status == "active",
    ).first()

    if not enrollment:
        raise HTTPException(
            400,
            "The student does not have an active enrollment for this academic year",
        )

    existing = db.query(StudentInvoice).filter(
        StudentInvoice.school_id == school_id,
        StudentInvoice.student_id == student.id,
        StudentInvoice.fee_structure_id == structure.id,
    ).first()

    if existing:
        raise HTTPException(
            409,
            "An invoice already exists for this student and fee structure",
        )

    structure_items = db.query(FeeStructureItem).filter(
        FeeStructureItem.school_id == school_id,
        FeeStructureItem.fee_structure_id == structure.id,
    ).all()

    if not structure_items:
        raise HTTPException(
            400,
            "Add fee items to this fee structure before generating invoices",
        )

    total = sum(
        (Decimal(str(item.amount)) for item in structure_items),
        Decimal("0.00"),
    )

    invoice = StudentInvoice(
        school_id=school_id,
        student_id=student.id,
        enrollment_id=enrollment.id,
        academic_year_id=structure.academic_year_id,
        classroom_id=structure.classroom_id,
        fee_structure_id=structure.id,
        invoice_number=generate_reference("INV"),
        total_amount=total,
        due_date=data.due_date,
        status="unpaid",
    )

    try:
        db.add(invoice)
        db.flush()

        for item in structure_items:
            db.add(
                StudentInvoiceItem(
                    school_id=school_id,
                    invoice_id=invoice.id,
                    fee_category_id=item.fee_category_id,
                    description=item.description or "School fees",
                    amount=item.amount,
                )
            )

        db.commit()
        db.refresh(invoice)

    except Exception:
        db.rollback()
        raise

    return invoice


def list_student_invoices(
    db: Session,
    school_id,
    student_id=None,
):
    query = db.query(StudentInvoice).filter(
        StudentInvoice.school_id == school_id,
    )

    if student_id:
        query = query.filter(
            StudentInvoice.student_id == student_id
        )

    return query.order_by(
        StudentInvoice.issued_at.desc()
    ).all()


# -------------------------
# Record Payments
# -------------------------

def record_fee_payment(
    db: Session,
    school_id,
    data,
    actor_user_id=None,

):
    student = db.query(Student).filter(
        Student.id == data.student_id,
        Student.school_id == school_id,
        Student.status == "active",
    ).first()

    if not student:
        raise HTTPException(404, "Active student not found")

    payment = FeePayment(
        school_id=school_id,
        student_id=student.id,
        receipt_number=generate_reference("RCT"),
        amount=data.amount,
        payment_method=data.payment_method,
        transaction_reference=data.transaction_reference,
        payment_date=data.payment_date,
        notes=data.notes,
    )

    db.add(payment)
    db.flush()

    write_fee_audit_log(
        db=db,
        school_id=school_id,
        actor_user_id=actor_user_id,
        action="PAYMENT_RECORDED",
        entity_type="FeePayment",
        entity_id=payment.id,
        description=f"Payment recorded. Receipt: {payment.receipt_number}",
        new_values={
            "receipt_number": str(payment.receipt_number),
            "student_id": str(payment.student_id),
            "amount": str(payment.amount),
            "method": str(payment.method),
            "transaction_reference": (
                str(payment.transaction_reference)
                if payment.transaction_reference else None
            ),
            "payment_date": (
                payment.payment_date.isoformat()
                if payment.payment_date else None
            ),
        },
    )

    db.commit()
    db.refresh(payment)
    return payment

    try:
        db.commit()
        db.refresh(payment)
    except Exception:
        db.rollback()
        raise

    return payment


# -------------------------
# Allocate Payments
# -------------------------

def allocate_payment(
    db: Session,
    school_id,
    data,
    actor_user_id=None,

):
    payment = get_payment(
        db,
        school_id,
        data.payment_id,
        lock=True,
    )

    invoice = get_invoice(
        db,
        school_id,
        data.invoice_id,
        lock=True,
    )

    if payment.student_id != invoice.student_id:
        raise HTTPException(
            400,
            "Payment and invoice must belong to the same student",
        )

    if invoice.status == "void":
        raise HTTPException(
            400,
            "Cannot allocate payment to a void invoice",
        )

    payment_allocated = get_payment_allocated_amount(
        db,
        school_id,
        payment.id,
    )

    invoice_allocated = get_invoice_allocated_amount(
        db,
        school_id,
        invoice.id,
    )

    payment_balance = payment.amount - payment_allocated
    invoice_balance = invoice.total_amount - invoice_allocated

    if data.amount > payment_balance:
        raise HTTPException(
            400,
            f"Allocation exceeds unallocated payment balance: {payment_balance}",
        )

    if data.amount > invoice_balance:
        raise HTTPException(
            400,
            f"Allocation exceeds invoice balance: {invoice_balance}",
        )

    allocation = PaymentAllocation(
        school_id=school_id,
        payment_id=payment.id,
        invoice_id=invoice.id,
        amount=data.amount,
    )

    try:
        db.add(allocation)
        db.flush()

        update_invoice_status(db, invoice)

        write_fee_audit_log(
            db=db,
            school_id=school_id,
            actor_user_id=actor_user_id,
            action="PAYMENT_ALLOCATED",
            entity_type="PaymentAllocation",
            entity_id=allocation.id,
            description=(
                f"Payment allocated to invoice {invoice.invoice_number}"
            ),
            new_values={
                "payment_id": str(payment.id),
                "invoice_id": str(invoice.id),
                "student_id": str(invoice.student_id),
                "allocated_amount": str(allocation.amount),
                "invoice_status": str(invoice.status),
            },
        )

        db.commit()
        db.refresh(allocation)
        return allocation

    except Exception:
        db.rollback()
        raise

    return allocation


# -------------------------
# Financial Balances
# -------------------------

def get_invoice_balance(
    db: Session,
    school_id,
    invoice_id,
):
    invoice = get_invoice(
        db, school_id, invoice_id
    )

    allocated = get_invoice_allocated_amount(
        db, school_id, invoice.id
    )

    return {
        "invoice_id": invoice.id,
        "total_amount": invoice.total_amount,
        "paid_amount": allocated,
        "balance": invoice.total_amount - allocated,
        "status": invoice.status,
    }


def get_student_fee_balance(
    db: Session,
    school_id,
    student_id,
):
    invoices = db.query(StudentInvoice).filter(
        StudentInvoice.school_id == school_id,
        StudentInvoice.student_id == student_id,
        StudentInvoice.status != "void",
    ).all()

    total_invoiced = Decimal("0.00")
    total_paid = Decimal("0.00")

    for invoice in invoices:
        total_invoiced += Decimal(str(invoice.total_amount))
        total_paid += get_invoice_allocated_amount(
            db,
            school_id,
            invoice.id,
        )

    return {
        "student_id": student_id,
        "total_invoiced": total_invoiced,
        "total_paid": total_paid,
        "outstanding_balance": total_invoiced - total_paid,
    }


def get_payment_receipt(db: Session, school_id, payment_id):
    payment = (
        db.query(FeePayment)
        .filter(
            FeePayment.id == payment_id,
            FeePayment.school_id == school_id,
        )
        .first()
    )

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found",
        )

    student = (
        db.query(Student)
        .filter(
            Student.id == payment.student_id,
            Student.school_id == school_id,
        )
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student associated with this payment was not found",
        )

    allocation_rows = (
        db.query(
            PaymentAllocation,
            StudentInvoice.invoice_number,
        )
        .join(
            StudentInvoice,
            PaymentAllocation.invoice_id == StudentInvoice.id,
        )
        .filter(
            PaymentAllocation.payment_id == payment.id,
            PaymentAllocation.school_id == school_id,
            StudentInvoice.school_id == school_id,
        )
        .order_by(PaymentAllocation.allocated_at.asc())
        .all()
    )

    allocations = [
        {
            "invoice_id": allocation.invoice_id,
            "invoice_number": invoice_number,
            "amount": allocation.amount,
            "allocated_at": allocation.allocated_at,
        }
        for allocation, invoice_number in allocation_rows
    ]

    total_allocated = sum(
        (allocation.amount for allocation, _ in allocation_rows),
        Decimal("0.00"),
    )

    unallocated_amount = payment.amount - total_allocated

    return {
        "payment": payment,
        "student_name": (
            f"{student.first_name} {student.last_name}"
        ),
        "allocations": allocations,
        "total_allocated": total_allocated,
        "unallocated_amount": unallocated_amount,
    }