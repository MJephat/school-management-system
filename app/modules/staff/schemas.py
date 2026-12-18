
from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class StaffCreate(BaseModel):
    staff_number: str = Field(min_length=1, max_length=50)
    first_name: str = Field(min_length=2, max_length=100)
    last_name: str = Field(min_length=2, max_length=100)
    email: EmailStr | None = None
    phone: str = Field(min_length=7, max_length=30)
    gender: str | None = Field(default=None, max_length=20)
    date_of_birth: date | None = None
    department_id: UUID | None = None
    user_id: UUID | None = None
    staff_category: str = "TEACHING"
    job_title: str = Field(min_length=2, max_length=150)
    employment_type: str = "PERMANENT"
    employment_date: date
    termination_date: date | None = None
    address: str | None = None

    @model_validator(mode="after")
    def validate_staff(self):
        if self.staff_category not in {"TEACHING", "NON_TEACHING"}:
            raise ValueError("Invalid staff category")

        if self.employment_type not in {
            "PERMANENT", "CONTRACT", "TEMPORARY", "PART_TIME"
        }:
            raise ValueError("Invalid employment type")

        if (
            self.termination_date
            and self.termination_date < self.employment_date
        ):
            raise ValueError("Termination date cannot precede employment date")

        return self


class StaffUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=2, max_length=100)
    last_name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=7, max_length=30)
    gender: str | None = None
    date_of_birth: date | None = None
    department_id: UUID | None = None
    job_title: str | None = None
    employment_type: str | None = None
    employment_date: date | None = None
    termination_date: date | None = None
    status: str | None = None
    address: str | None = None
    is_active: bool | None = None


class StaffResponse(BaseModel):
    id: UUID
    school_id: UUID
    user_id: UUID | None
    department_id: UUID | None
    staff_number: str
    first_name: str
    last_name: str
    email: str | None
    phone: str
    gender: str | None
    date_of_birth: date | None
    staff_category: str
    job_title: str
    employment_type: str
    employment_date: date
    termination_date: date | None
    status: str
    address: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TeacherProfileCreate(BaseModel):
    tsc_number: str | None = Field(default=None, max_length=50)
    highest_qualification: str | None = Field(default=None, max_length=150)
    specialization: str | None = None
    years_of_experience: str | None = Field(default=None, max_length=20)
    is_class_teacher: bool = False


class TeacherProfileResponse(BaseModel):
    id: UUID
    school_id: UUID
    staff_id: UUID
    tsc_number: str | None
    highest_qualification: str | None
    specialization: str | None
    years_of_experience: str | None
    is_class_teacher: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TeacherSubjectCreate(BaseModel):
    subject_id: UUID


class TeacherSubjectResponse(BaseModel):
    id: UUID
    school_id: UUID
    teacher_id: UUID
    subject_id: UUID
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
