from uuid import UUID
from pydantic import BaseModel, EmailStr, Field

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class SchoolSelectionRequest(BaseModel):
    school_id: UUID


class SchoolSummary(BaseModel):
    id: str
    name: str
    slug: str
    roles: list[str]


class UserSummary(BaseModel):
    id: str
    email: EmailStr
    first_name: str
    last_name: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserSummary
    school: SchoolSummary | None = None
    available_schools: list[SchoolSummary] = Field(
    default_factory=list
)
