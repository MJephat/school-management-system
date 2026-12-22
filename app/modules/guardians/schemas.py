from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class GuardianCreate(BaseModel):
    first_name: str = Field(min_length=2, max_length=100)
    last_name: str = Field(min_length=2, max_length=100)
    email: EmailStr | None = None
    phone: str = Field(min_length=7, max_length=30)
    alternative_phone: str | None = Field(default=None, max_length=30)
    occupation: str | None = Field(default=None, max_length=150)
    address: str | None = Field(default=None, max_length=255)


class GuardianUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=2, max_length=100)
    last_name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=7, max_length=30)
    alternative_phone: str | None = None
    occupation: str | None = None
    address: str | None = None
    is_active: bool | None = None


class GuardianResponse(BaseModel):
    id: UUID
    school_id: UUID
    first_name: str
    last_name: str
    email: str | None
    phone: str
    alternative_phone: str | None
    occupation: str | None
    address: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StudentGuardianCreate(BaseModel):
    guardian_id: UUID
    relationship: str = Field(min_length=2, max_length=50)
    is_primary: bool = False
    is_emergency_contact: bool = False
    can_pickup: bool = False
    receives_notifications: bool = True


class StudentGuardianUpdate(BaseModel):
    relationship: str | None = Field(default=None, min_length=2, max_length=50)
    is_primary: bool | None = None
    is_emergency_contact: bool | None = None
    can_pickup: bool | None = None
    receives_notifications: bool | None = None


class StudentGuardianResponse(BaseModel):
    id: UUID
    school_id: UUID
    student_id: UUID
    guardian_id: UUID
    relationship: str
    is_primary: bool
    is_emergency_contact: bool
    can_pickup: bool
    receives_notifications: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
