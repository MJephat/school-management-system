
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_permission

from app.modules.examinations import report_service
from app.modules.examinations.report_models import (
    StudentReportCard,
    ReportCardSubjectResult,
    ReportCardComponentResult,
)
from app.modules.examinations.schemas import (
    GenerateReportCardsRequest,
    StudentReportCardResponse,
    ReportCardSubjectResultResponse,
    ReportCardComponentResultResponse,
)


router = APIRouter(
    prefix="/report-cards",
    tags=["Report Cards"],
)


def build_report_card_response(db: Session, report):
    subjects = (
        db.query(ReportCardSubjectResult)
        .filter(
            ReportCardSubjectResult.report_card_id == report.id,
            ReportCardSubjectResult.school_id == report.school_id,
        )
        .all()
    )

    subject_results = []

    for subject in subjects:
        components = (
            db.query(ReportCardComponentResult)
            .filter(
                ReportCardComponentResult.subject_result_id == subject.id,
                ReportCardComponentResult.school_id == report.school_id,
            )
            .all()
        )

        subject_results.append(
            ReportCardSubjectResultResponse(
                id=subject.id,
                subject_id=subject.subject_id,
                subject_name=subject.subject_name,
                total_score=subject.total_score,
                grade=subject.grade,
                points=subject.points,
                remarks=subject.remarks,
                components=[
                    ReportCardComponentResultResponse.model_validate(c)
                    for c in components
                ],
            )
        )

    return StudentReportCardResponse(
        id=report.id,
        examination_id=report.examination_id,
        student_id=report.student_id,
        enrollment_id=report.enrollment_id,
        classroom_id=report.classroom_id,
        total_score=report.total_score,
        average_score=report.average_score,
        overall_grade=report.overall_grade,
        aggregate_points=report.aggregate_points,
        position=report.position,
        status=report.status,
        generated_at=report.generated_at,
        published_at=report.published_at,
        subjects=subject_results,
    )


# --------------------------------------------------
# GENERATE REPORT CARDS
# --------------------------------------------------

@router.post(
    "/generate",
    response_model=list[StudentReportCardResponse],
    status_code=201,
)
def generate_report_cards(
    data: GenerateReportCardsRequest,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.manage")),
):
    reports = report_service.generate_class_report_cards(
        db=db,
        school_id=membership.school_id,
        examination_id=data.examination_id,
        classroom_id=data.classroom_id,
        grading_scale_id=data.grading_scale_id,
    )

    return [
        build_report_card_response(db, report)
        for report in reports
    ]


# --------------------------------------------------
# VIEW INDIVIDUAL REPORT CARD
# --------------------------------------------------

@router.get(
    "/{report_card_id}",
    response_model=StudentReportCardResponse,
)
def get_report_card(
    report_card_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("reports.view")),
):
    report = (
        db.query(StudentReportCard)
        .filter(
            StudentReportCard.id == report_card_id,
            StudentReportCard.school_id == membership.school_id,
        )
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report card not found",
        )

    return build_report_card_response(db, report)


# --------------------------------------------------
# LIST CLASSROOM REPORT CARDS
# --------------------------------------------------

@router.get(
    "/examinations/{examination_id}/classrooms/{classroom_id}",
    response_model=list[StudentReportCardResponse],
)
def list_class_report_cards(
    examination_id: UUID,
    classroom_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("reports.view")),
):
    reports = (
        db.query(StudentReportCard)
        .filter(
            StudentReportCard.school_id == membership.school_id,
            StudentReportCard.examination_id == examination_id,
            StudentReportCard.classroom_id == classroom_id,
        )
        .order_by(
            StudentReportCard.position.asc(),
            StudentReportCard.student_id,
        )
        .all()
    )

    return [
        build_report_card_response(db, report)
        for report in reports
    ]


# --------------------------------------------------
# PUBLISH INDIVIDUAL REPORT CARD
# --------------------------------------------------

@router.post(
    "/{report_card_id}/publish",
    response_model=StudentReportCardResponse,
)
def publish_report_card(
    report_card_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("reports.publish")),
):
    report = (
        db.query(StudentReportCard)
        .filter(
            StudentReportCard.id == report_card_id,
            StudentReportCard.school_id == membership.school_id,
        )
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report card not found",
        )

    if report.status == "published":
        raise HTTPException(
            status_code=400,
            detail="Report card is already published",
        )

    report.status = "published"
    report.published_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(report)

    return build_report_card_response(db, report)


# --------------------------------------------------
# PUBLISH ALL CLASSROOM REPORT CARDS
# --------------------------------------------------

@router.post(
    "/examinations/{examination_id}/classrooms/{classroom_id}/publish",
    response_model=list[StudentReportCardResponse],
)
def publish_class_report_cards(
    examination_id: UUID,
    classroom_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("reports.publish")),
):
    reports = (
        db.query(StudentReportCard)
        .filter(
            StudentReportCard.school_id == membership.school_id,
            StudentReportCard.examination_id == examination_id,
            StudentReportCard.classroom_id == classroom_id,
        )
        .all()
    )

    if not reports:
        raise HTTPException(
            status_code=404,
            detail="No report cards found for this classroom",
        )

    published_at = datetime.now(timezone.utc)

    for report in reports:
        if report.status != "published":
            report.status = "published"
            report.published_at = published_at

    db.commit()

    for report in reports:
        db.refresh(report)

    return [
        build_report_card_response(db, report)
        for report in reports
    ]
