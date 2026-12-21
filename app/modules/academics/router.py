
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_permission

from app.modules.academics import service
from app.modules.academics.models import (
    GradeLevel,
    Stream,
    Department,
    Pathway,
    Subject,
    Classroom,
    ClassSubject,
)
from app.modules.academics.schema import (
    GradeLevelCreate,
    GradeLevelResponse,
    StreamCreate,
    StreamResponse,
    DepartmentCreate,
    DepartmentResponse,
    SubjectCreate,
    SubjectResponse,
    PathwayCreate,
    PathwayResponse,
    ClassroomCreate,
    ClassroomResponse,
    ClassSubjectCreate,
    ClassSubjectResponse,
)

router = APIRouter(
    prefix="/academics",
    tags=["Academic Structure"],
)


# -------------------------
# Grade levels
# -------------------------

@router.post(
    "/grade-levels",
    response_model=GradeLevelResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_grade_level(
    data: GradeLevelCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.manage")),
):
    return service.create_record(
        db, GradeLevel, data.model_dump(), membership.school_id
    )


@router.get("/grade-levels", response_model=list[GradeLevelResponse])
def get_grade_levels(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.view")),
):
    return service.list_records(db, GradeLevel, membership.school_id)


# -------------------------
# Streams
# -------------------------

@router.post(
    "/streams",
    response_model=StreamResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_stream(
    data: StreamCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.manage")),
):
    return service.create_record(
        db, Stream, data.model_dump(), membership.school_id
    )


@router.get("/streams", response_model=list[StreamResponse])
def get_streams(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.view")),
):
    return service.list_records(db, Stream, membership.school_id)


# -------------------------
# Departments
# -------------------------

@router.post(
    "/departments",
    response_model=DepartmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_department(
    data: DepartmentCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.manage")),
):
    return service.create_record(
        db, Department, data.model_dump(), membership.school_id
    )


@router.get("/departments", response_model=list[DepartmentResponse])
def get_departments(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.view")),
):
    return service.list_records(db, Department, membership.school_id)


# -------------------------
# Subjects
# -------------------------

@router.post(
    "/subjects",
    response_model=SubjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_subject(
    data: SubjectCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("subjects.manage")),
):
    return service.create_subject(db, data, membership.school_id)


@router.get("/subjects", response_model=list[SubjectResponse])
def get_subjects(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("subjects.view")),
):
    return service.list_records(db, Subject, membership.school_id)


# -------------------------
# CBC pathways
# -------------------------

@router.post(
    "/pathways",
    response_model=PathwayResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_pathway(
    data: PathwayCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.manage")),
):
    return service.create_record(
        db, Pathway, data.model_dump(), membership.school_id
    )


@router.get("/pathways", response_model=list[PathwayResponse])
def get_pathways(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.view")),
):
    return service.list_records(db, Pathway, membership.school_id)


# -------------------------
# Classrooms
# -------------------------

@router.post(
    "/classrooms",
    response_model=ClassroomResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_classroom(
    data: ClassroomCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.manage")),
):
    return service.create_classroom(db, data, membership.school_id)


@router.get("/classrooms", response_model=list[ClassroomResponse])
def get_classrooms(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("academics.view")),
):
    return service.list_records(db, Classroom, membership.school_id)


# -------------------------
# Assign subjects to classes
# -------------------------

@router.post(
    "/class-subjects",
    response_model=ClassSubjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def assign_subject_to_class(
    data: ClassSubjectCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("subjects.manage")),
):
    return service.create_class_subject(db, data, membership.school_id)


@router.get(
    "/class-subjects",
    response_model=list[ClassSubjectResponse],
)
def get_class_subjects(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("subjects.view")),
):
    return service.list_records(db, ClassSubject, membership.school_id)
