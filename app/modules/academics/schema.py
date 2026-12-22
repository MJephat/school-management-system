
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


class GradeLevelCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    code: str = Field(min_length=1, max_length=30)
    curriculum: str = Field(pattern=r"^(8-4-4|CBC)$")
    level_order: int = Field(ge=1)


class GradeLevelResponse(GradeLevelCreate):
    id: UUID
    school_id: UUID
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class StreamCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None


class StreamResponse(StreamCreate):
    id: UUID
    school_id: UUID
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class DepartmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    code: str = Field(min_length=1, max_length=30)
    description: str | None = None


class DepartmentResponse(DepartmentCreate):
    id: UUID
    school_id: UUID
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class SubjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    code: str = Field(min_length=1, max_length=30)
    department_id: UUID | None = None
    description: str | None = None
    is_compulsory: bool = False


class SubjectResponse(SubjectCreate):
    id: UUID
    school_id: UUID
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class PathwayCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    code: str = Field(min_length=1, max_length=30)
    description: str | None = None


class PathwayResponse(PathwayCreate):
    id: UUID
    school_id: UUID
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ClassroomCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    academic_year_id: UUID
    grade_level_id: UUID
    stream_id: UUID | None = None
    capacity: int = Field(default=40, ge=0)
    room_number: str | None = Field(default=None, max_length=30)


class ClassroomResponse(ClassroomCreate):
    id: UUID
    school_id: UUID
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ClassSubjectCreate(BaseModel):
    classroom_id: UUID
    subject_id: UUID
    is_compulsory: bool = True


class ClassSubjectResponse(ClassSubjectCreate):
    id: UUID
    school_id: UUID

    model_config = ConfigDict(from_attributes=True)
