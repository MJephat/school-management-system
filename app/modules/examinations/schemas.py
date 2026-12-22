
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ExaminationCreate(BaseModel):
    academic_year_id: UUID
    name: str = Field(min_length=2, max_length=150)
    exam_type: str = Field(min_length=2, max_length=50)
    term: str = Field(min_length=1, max_length=50)
    start_date: date
    end_date: date
    description: str | None = None

    @field_validator("end_date")
    @classmethod
    def validate_dates(cls, value, info):
        start_date = info.data.get("start_date")
        if start_date and value < start_date:
            raise ValueError("End date cannot be before start date")
        return value


class ExaminationResponse(BaseModel):
    id: UUID
    school_id: UUID
    academic_year_id: UUID
    name: str
    exam_type: str
    term: str
    start_date: date
    end_date: date
    status: str
    description: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AssessmentComponentCreate(BaseModel):
    classroom_id: UUID
    subject_id: UUID
    name: str = Field(min_length=2, max_length=150)
    assessment_type: str = Field(min_length=2, max_length=50)
    max_score: Decimal = Field(gt=0, max_digits=7, decimal_places=2)
    weight: Decimal = Field(default=Decimal("100"), ge=0, le=100)

class AssessmentComponentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    assessment_type: str | None = Field(default=None, min_length=2, max_length=50)
    max_score: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=7,
        decimal_places=2
    )
    weight: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
        max_digits=7,
        decimal_places=2
    )

class AssessmentComponentResponse(BaseModel):
    id: UUID
    school_id: UUID
    examination_id: UUID
    classroom_id: UUID
    subject_id: UUID
    name: str
    assessment_type: str
    max_score: Decimal
    weight: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StudentMarkItemCreate(BaseModel):
    student_id: UUID
    score: Decimal = Field(ge=0, max_digits=7, decimal_places=2)
    remarks: str | None = Field(default=None, max_length=500)


class BulkMarksCreate(BaseModel):
    records: list[StudentMarkItemCreate] = Field(min_length=1)


class StudentMarkResponse(BaseModel):
    id: UUID
    assessment_component_id: UUID
    student_id: UUID
    enrollment_id: UUID
    score: Decimal
    remarks: str | None
    entered_by: UUID
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class GradingScaleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    curriculum: str = "BOTH"
    description: str | None = None


class GradeBandCreate(BaseModel):
    grade: str = Field(min_length=1, max_length=10)
    minimum_score: Decimal = Field(ge=0, le=100)
    maximum_score: Decimal = Field(ge=0, le=100)
    points: Decimal | None = Field(default=None, ge=0)
    remarks: str | None = Field(default=None, max_length=255)

    @field_validator("maximum_score")
    @classmethod
    def validate_range(cls, value, info):
        minimum = info.data.get("minimum_score")
        if minimum is not None and value < minimum:
            raise ValueError("Maximum score cannot be below minimum score")
        return value

class StudentMarkUpdate(BaseModel):
    score: Decimal = Field(ge=0, max_digits=7, decimal_places=2)
    remarks: str | None = Field(default=None, max_length=500)


class GradingScaleResponse(BaseModel):
    id: UUID
    school_id: UUID
    name: str
    curriculum: str
    description: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GradeBandResponse(BaseModel):
    id: UUID
    grading_scale_id: UUID
    grade: str
    minimum_score: Decimal
    maximum_score: Decimal
    points: Decimal | None
    remarks: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



class ReportCardComponentResultResponse(BaseModel):
    id: UUID
    assessment_component_id: UUID
    component_name: str
    score: Decimal
    max_score: Decimal
    weight: Decimal
    weighted_contribution: Decimal

    model_config = ConfigDict(from_attributes=True)


class ReportCardSubjectResultResponse(BaseModel):
    id: UUID
    subject_id: UUID
    subject_name: str
    total_score: Decimal
    grade: str | None
    points: Decimal | None
    remarks: str | None
    components: list[ReportCardComponentResultResponse] = []

    model_config = ConfigDict(from_attributes=True)


class StudentReportCardResponse(BaseModel):
    id: UUID
    examination_id: UUID
    student_id: UUID
    enrollment_id: UUID
    classroom_id: UUID
    total_score: Decimal | None
    average_score: Decimal | None
    overall_grade: str | None
    aggregate_points: Decimal | None
    position: int | None
    status: str
    generated_at: datetime
    published_at: datetime | None = None
    subjects: list[ReportCardSubjectResultResponse] = []

    model_config = ConfigDict(from_attributes=True)


class GenerateReportCardsRequest(BaseModel):
    examination_id: UUID
    classroom_id: UUID
    grading_scale_id: UUID
