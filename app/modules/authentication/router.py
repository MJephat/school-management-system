from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.database import get_db
from app.models.user import User
from app.models.membership import ( SchoolMembership, MembershipStatus,)
from app.models.school import School, SchoolStatus
from app.models.role import MembershipRole

from app.schemas.auth import (LoginRequest, SchoolSelectionRequest, TokenResponse, UserSummary, SchoolSummary,)

from app.core.security import (verify_password, create_access_token,)
from app.core.config import settings
from app.core.dependencies import ( get_current_user, get_current_membership)


router = APIRouter(prefix="/auth", tags=["Authentication"])


def build_school_summary(membership):
    roles = [
        item.role.key
        for item in membership.membership_roles
    ]

    return SchoolSummary(
        id=str(membership.school.id),
        name=membership.school.name,
        slug=membership.school.slug,
        roles=roles,
    )


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db),
):

    email = str(data.email).lower().strip()

    user = db.query(User).filter(
        func.lower(User.email) == email
    ).first()

    if not user or not verify_password(
        data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive"
        )

    memberships = db.query(SchoolMembership).filter(
        SchoolMembership.user_id == user.id,
        SchoolMembership.status == MembershipStatus.ACTIVE
    ).all()

    available_schools = [
        build_school_summary(membership)
        for membership in memberships
        if membership.school.status == SchoolStatus.ACTIVE
        and membership.school.is_active
    ]

    token = create_access_token(user_id=user.id)

    return TokenResponse(
        access_token=token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserSummary(
            id=str(user.id),
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
        ),
        available_schools=available_schools,
    )


@router.post("/select-school", response_model=TokenResponse)
def select_school(
    data: SchoolSelectionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    school_id = data.school_id
  

    membership = db.query(SchoolMembership).filter(
        SchoolMembership.user_id == current_user.id,
        SchoolMembership.school_id == school_id,
        SchoolMembership.status == MembershipStatus.ACTIVE
    ).first()

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="You do not belong to this school"
        )

    school = membership.school

    if (
        school.status != SchoolStatus.ACTIVE
        or not school.is_active
    ):
        raise HTTPException(
            status_code=403,
            detail="This school is inactive"
        )

    token = create_access_token(
        user_id=current_user.id,
        school_id=school.id,
    )

    return TokenResponse(
        access_token=token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserSummary(
            id=str(current_user.id),
            email=current_user.email,
            first_name=current_user.first_name,
            last_name=current_user.last_name,
        ),
        school=build_school_summary(membership),
        available_schools=[],
    )



@router.get("/me")
def get_my_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "is_active": current_user.is_active,
    }


@router.get("/current-school")
def get_current_school(
    membership: SchoolMembership = Depends(get_current_membership)):
    return {
        "id": str(membership.school.id),
        "name": membership.school.name,
        "slug": membership.school.slug,
        "role": [
            item.role.key
            for item in membership.membership_roles
        ],
    }
