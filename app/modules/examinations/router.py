
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_permission

from app.modules.examinations import service
from app.modules.examinations.schemas import (
    ExaminationCreate,
    ExaminationResponse,
    AssessmentComponentCreate,
    AssessmentComponentResponse,
    BulkMarksCreate,
    StudentMarkResponse,
    StudentMarkUpdate,
    GradingScaleCreate,
    GradingScaleResponse,
    GradeBandCreate,
    GradeBandResponse,
    AssessmentComponentUpdate,
)
from app.modules.examinations.models import AssessmentComponent


router = APIRouter(
    prefix="/examinations",
    tags=["Examination & Assessment Management"],
)


# --------------------------------------------------
# EXAMINATIONS
# --------------------------------------------------

@router.post(
    "/",
    response_model=ExaminationResponse,
    status_code=201,
)
def create_examination(
    data: ExaminationCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.manage")),
):
    return service.create_examination(
        db,
        membership.school_id,
        data,
    )


@router.get(
    "/",
    response_model=list[ExaminationResponse],
)
def list_examinations(
    academic_year_id: UUID | None = None,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.view")),
):
    return service.list_examinations(
        db,
        membership.school_id,
        academic_year_id,
    )


@router.get(
    "/{examination_id}",
    response_model=ExaminationResponse,
)
def get_examination(
    examination_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.view")),
):
    return service.get_examination(
        db,
        membership.school_id,
        examination_id,
    )


@router.patch(
    "/{examination_id}/status",
    response_model=ExaminationResponse,
)
def update_examination_status(
    examination_id: UUID,
    status: str,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("examinations.publish")),
):
    return service.change_examination_status(
        db,
        membership.school_id,
        examination_id,
        status.lower(),
    )


# --------------------------------------------------
# ASSESSMENT COMPONENTS
# --------------------------------------------------

@router.post(
    "/{examination_id}/components",
    response_model=AssessmentComponentResponse,
    status_code=201,
)
def create_assessment_component(
    examination_id: UUID,
    data: AssessmentComponentCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.manage")),
):
    return service.create_assessment_component(
        db,
        membership.school_id,
        examination_id,
        data,
    )


@router.get(
    "/{examination_id}/components",
    response_model=list[AssessmentComponentResponse],
)
def list_assessment_components(
    examination_id: UUID,
    classroom_id: UUID | None = None,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.view")),
):
    return service.list_assessment_components(
        db,
        membership.school_id,
        examination_id,
        classroom_id,
    )


@router.patch(
    "/components/{component_id}",
    response_model=AssessmentComponentResponse,
)
def update_assessment_component(
    component_id: UUID,
    data: AssessmentComponentUpdate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.manage")),
):
    component = db.query(AssessmentComponent).filter(
        AssessmentComponent.id == component_id,
        AssessmentComponent.school_id == membership.school_id,
    ).first()

    if not component:
        raise HTTPException(
            status_code=404,
            detail="Assessment component not found",
        )

    updates = data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(component, field, value)

    db.commit()
    db.refresh(component)

    return component


# --------------------------------------------------
# STUDENT MARKS
# --------------------------------------------------

@router.post(
    "/components/{component_id}/marks/bulk",
    response_model=list[StudentMarkResponse],
    status_code=201,
)
def enter_bulk_marks(
    component_id: UUID,
    data: BulkMarksCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.manage")),
):
    return service.enter_bulk_marks(
        db,
        membership.school_id,
        membership.user_id,
        component_id,
        data,
    )


@router.get(
    "/components/{component_id}/marks",
    response_model=list[StudentMarkResponse],
)
def list_component_marks(
    component_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.view")),
):
    return service.list_component_marks(
        db,
        membership.school_id,
        component_id,
    )


@router.patch(
    "/marks/{mark_id}",
    response_model=StudentMarkResponse,
)
def update_student_mark(
    mark_id: UUID,
    data: StudentMarkUpdate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.manage")),
):
    return service.update_student_mark(
        db,
        membership.school_id,
        mark_id,
        data.score,
        data.remarks,
    )


# --------------------------------------------------
# GRADING SCALES
# --------------------------------------------------

@router.post(
    "/grading-scales",
    response_model=GradingScaleResponse,
    status_code=201,
)
def create_grading_scale(
    data: GradingScaleCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.manage")),
):
    return service.create_grading_scale(
        db,
        membership.school_id,
        data,
    )


@router.get(
    "/grading-scales",
    response_model=list[GradingScaleResponse],
)
def list_grading_scales(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.view")),
):
    return service.list_grading_scales(
        db,
        membership.school_id,
    )


@router.post(
    "/grading-scales/{grading_scale_id}/bands",
    response_model=GradeBandResponse,
    status_code=201,
)
def add_grade_band(
    grading_scale_id: UUID,
    data: GradeBandCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.manage")),
):
    return service.add_grade_band(
        db,
        membership.school_id,
        grading_scale_id,
        data,
    )


@router.get(
    "/grading-scales/{grading_scale_id}/bands",
    response_model=list[GradeBandResponse],
)
def list_grade_bands(
    grading_scale_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("assessments.view")),
):
    return service.list_grade_bands(
        db,
        membership.school_id,
        grading_scale_id,
    )
