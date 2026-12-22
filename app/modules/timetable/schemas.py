from datetime import datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PeriodCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    period_number: int = Field(gt=0)
    start_time: time
    end_time: time
    period_type: str = "LESSON"

    @model_validator(mode="after")
    def validate_period(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time")

        if self.period_type not in {
            "LESSON", "BREAK", "LUNCH", "ASSEMBLY"
        }:
            raise ValueError("Invalid period type")

        return self


class PeriodResponse(BaseModel):
    id: UUID
    school_id: UUID
    name: str
    period_number: int
    start_time: time
    end_time: time
    period_type: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TimetableCreate(BaseModel):
    academic_year_id: UUID
    classroom_id: UUID
    name: str = Field(min_length=2, max_length=150)


class TimetableResponse(BaseModel):
    id: UUID
    school_id: UUID
    academic_year_id: UUID
    classroom_id: UUID
    name: str
    status: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TimetableEntryCreate(BaseModel):
    teacher_id: UUID
    subject_id: UUID
    period_id: UUID
    day_of_week: str

    @model_validator(mode="after")
    def validate_day(self):
        self.day_of_week = self.day_of_week.upper()

        if self.day_of_week not in {
            "MONDAY", "TUESDAY", "WEDNESDAY",
            "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY",
        }:
            raise ValueError("Invalid day of week")

        return self


class TimetableEntryResponse(BaseModel):
    id: UUID
    school_id: UUID
    timetable_id: UUID
    classroom_id: UUID
    teacher_id: UUID
    subject_id: UUID
    period_id: UUID
    day_of_week: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
