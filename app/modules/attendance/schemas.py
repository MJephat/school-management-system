
from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


ATTENDANCE_STATUSES = {"present", "absent", "late", "excused"}


class AttendanceItemCreate(BaseModel):
    student_id: UUID
    status: str = "present"
    remarks: str | None = Field(default=None, max_length=500)

    @field_validator("status")
    @classmethod
    def validate_status(cls, value):
        value = value.lower()
        if value not in ATTENDANCE_STATUSES:
            raise ValueError("Invalid attendance status")
        return value


class AttendanceSessionCreate(BaseModel):
    classroom_id: UUID
    academic_year_id: UUID
    attendance_date: date
    records: list[AttendanceItemCreate] = Field(min_length=1)


class AttendanceItemResponse(BaseModel):
    id: UUID
    student_id: UUID
    enrollment_id: UUID
    class_history_id: UUID
    status: str
    remarks: str | None
    marked_by: UUID
    marked_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AttendanceSessionResponse(BaseModel):
    id: UUID
    school_id: UUID
    classroom_id: UUID
    academic_year_id: UUID
    attendance_date: date
    status: str
    recorded_by: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AttendanceUpdate(BaseModel):
    status: str
    remarks: str | None = Field(default=None, max_length=500)

    @field_validator("status")
    @classmethod
    def validate_status(cls, value):
        value = value.lower()
        if value not in ATTENDANCE_STATUSES:
            raise ValueError("Invalid attendance status")
        return value
