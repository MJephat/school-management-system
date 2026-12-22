from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


StudentStatus = Literal[
    "active",
    "inactive",
    "graduated",
    "transferred",
    "withdrawn",
]

EnrollmentStatus = Literal[
    "active",
    "completed",
    "withdrawn",
    "suspended",
]


class StudentCreate(BaseModel):
    admission_number: str = Field(min_length=1, max_length=50)
    first_name: str = Field(min_length=2, max_length=100)
    middle_name: str | None = Field(default=None, max_length=100)
    last_name: str = Field(min_length=2, max_length=100)

    gender: Literal["male", "female", "other"] | None = None
    date_of_birth: date | None = None

    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=500)

    admission_date: date | None = None


class StudentUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=2, max_length=100)
    middle_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, min_length=2, max_length=100)
    gender: Literal["male", "female", "other"] | None = None
    date_of_birth: date | None = None
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=500)
    status: StudentStatus | None = None


class StudentResponse(BaseModel):
    id: UUID
    school_id: UUID
    admission_number: str
    first_name: str
    middle_name: str | None
    last_name: str
    gender: str | None
    date_of_birth: date | None
    email: EmailStr | None
    phone: str | None
    address: str | None
    admission_date: date
    status: str

    model_config = ConfigDict(from_attributes=True)


class EnrollmentCreate(BaseModel):
    academic_year_id: UUID
    enrollment_date: date | None = None


class EnrollmentResponse(BaseModel):
    id: UUID
    school_id: UUID
    student_id: UUID
    academic_year_id: UUID
    enrollment_date: date
    status: str

    model_config = ConfigDict(from_attributes=True)


class ClassPlacementCreate(BaseModel):
    enrollment_id: UUID
    classroom_id: UUID
    start_date: date


class ClassHistoryResponse(BaseModel):
    id: UUID
    school_id: UUID
    student_id: UUID
    enrollment_id: UUID
    classroom_id: UUID
    start_date: date
    end_date: date | None
    is_current: bool

    model_config = ConfigDict(from_attributes=True)
