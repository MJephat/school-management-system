from io import BytesIO
from decimal import Decimal
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def generate_payment_receipt_pdf(
    school,
    receipt_data: dict,
) -> bytes:

    payment = receipt_data["payment"]
    allocations = receipt_data["allocations"]

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="SchoolName",
            parent=styles["Title"],
            fontSize=19,
            alignment=TA_CENTER,
            spaceAfter=5,
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReceiptTitle",
            parent=styles["Heading2"],
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1F4E79"),
            spaceAfter=15,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SmallCenter",
            parent=styles["Normal"],
            fontSize=9,
            alignment=TA_CENTER,
        )
    )

    story = []

    # School heading
    story.append(
        Paragraph(escape(school.name), styles["SchoolName"])
    )

    school_contact = [
        value
        for value in [
            school.address,
            school.phone,
            school.email,
            school.country,
        ]
        if value
    ]

    story.append(
        Paragraph(
            escape(" | ".join(school_contact)),
            styles["SmallCenter"],
        )
    )

    story.append(Spacer(1, 12))

    story.append(
        Paragraph("OFFICIAL PAYMENT RECEIPT", styles["ReceiptTitle"])
    )

    # Payment information
    payment_data = [
        ["Receipt Number", str(payment.receipt_number)],
        ["Payment Date", payment.payment_date.strftime("%d %B %Y, %H:%M")],
        ["Student Name", receipt_data["student_name"]],
        ["Amount Paid", f"KSh {payment.amount:,.2f}"],
        ["Payment Method", str(payment.payment_method).upper()],
        [
            "Transaction Reference",
            payment.transaction_reference or "N/A",
        ],
    ]

    payment_table = Table(
        payment_data,
        colWidths=[55 * mm, 105 * mm],
    )

    payment_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F0F3F6")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ])
    )

    story.append(payment_table)
    story.append(Spacer(1, 18))

    # Invoice allocation details
    story.append(
        Paragraph("Payment Allocation Details", styles["Heading2"])
    )

    allocation_data = [
        ["Invoice Number", "Allocation Date", "Amount"]
    ]

    for allocation in allocations:
        allocation_data.append([
            str(allocation["invoice_number"]),
            allocation["allocated_at"].strftime("%d %b %Y"),
            f"KSh {Decimal(str(allocation['amount'])):,.2f}",
        ])

    if not allocations:
        allocation_data.append([
            "No allocations",
            "-",
            "KSh 0.00",
        ])

    allocation_table = Table(
        allocation_data,
        colWidths=[60 * mm, 55 * mm, 45 * mm],
    )

    allocation_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (2, 1), (2, -1), "RIGHT"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 8),
        ])
    )

    story.append(allocation_table)
    story.append(Spacer(1, 15))

    # Totals
    totals_data = [
        ["Total Paid", f"KSh {payment.amount:,.2f}"],
        [
            "Total Allocated",
            f"KSh {receipt_data['total_allocated']:,.2f}",
        ],
        [
            "Unallocated Amount",
            f"KSh {receipt_data['unallocated_amount']:,.2f}",
        ],
    ]

    totals_table = Table(
        totals_data,
        colWidths=[110 * mm, 50 * mm],
    )

    totals_table.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("LINEABOVE", (0, 0), (-1, 0), 1, colors.grey),
        ])
    )

    story.append(totals_table)
    story.append(Spacer(1, 35))

    story.append(
        Paragraph(
            "Received by: ______________________________",
            styles["Normal"],
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "Thank you for your payment.",
            styles["SmallCenter"],
        )
    )

    document.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes