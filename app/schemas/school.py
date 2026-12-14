from pydantic import BaseModel, EmailStr, Field


class SchoolRegistrationRequest(BaseModel):

    school_name: str = Field(min_length=2, max_length=200)

    school_email: EmailStr | None = None

    school_phone: str | None = Field(
        default=None,
        max_length=30
    )

    address: str | None = Field(
        default=None,
        max_length=500
    )

    country: str = Field(
        default="Kenya",
        max_length=100
    )

    admin_first_name: str = Field(
        min_length=2,
        max_length=100
    )

    admin_last_name: str = Field(
        min_length=2,
        max_length=100
    )

    admin_email: EmailStr

    password: str = Field(
        min_length=12,
        max_length=128
    )
