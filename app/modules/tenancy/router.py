
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.database import get_db
from app.schemas.school import SchoolRegistrationRequest
from app.schemas.auth import (TokenResponse, UserSummary, SchoolSummary,)
from app.modules.tenancy.service import create_school_registration
from app.core.security import create_access_token
from app.core.config import settings
from app.models.membership import MembershipStatus


router = APIRouter(prefix="/schools", tags=["Schools"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_school(
    data: SchoolRegistrationRequest,
    db: Session = Depends(get_db),
):

    try:
        school, user = create_school_registration(db, data)

        token = create_access_token(
            user_id=user.id,
            school_id=school.id,
        )

        return TokenResponse(
            access_token=token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserSummary(
                id=str(user.id),
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name,
            ),
            school=SchoolSummary(
                id=str(school.id),
                name=school.name,
                slug=school.slug,
                roles=["school_admin"],
            ),
            available_schools=[
                SchoolSummary(
                    id=str(school.id),
                    name=school.name,
                    slug=school.slug,
                    roles=["school_admin"],
                )
            ],
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A school or user with conflicting details already exists",
        )
