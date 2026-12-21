from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.models.membership import ( SchoolMembership, MembershipStatus,)
from app.models.school import School, SchoolStatus
from app.models.role import Role, MembershipRole
from app.models.permission import Permission, RolePermission


bearer_scheme = HTTPBearer(auto_error=False)


def get_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    )
):
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not credentials:
        raise unauthorized

    try:
        payload = decode_access_token(credentials.credentials)

        if payload.get("type") != "access":
            raise unauthorized

        return payload

    except (JWTError, ValueError):
        raise unauthorized


def get_current_user(
    payload: dict = Depends(get_token_payload),
    db: Session = Depends(get_db)
) -> User:

    try:
        user_id = UUID(payload.get("sub", ""))
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid user identifier"
        )

    user = db.query(User).filter(
        User.id == user_id,
        User.is_active.is_(True)
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User account is inactive or does not exist"
        )

    return user


def get_current_membership(
    payload: dict = Depends(get_token_payload),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> SchoolMembership:

    try:
        school_id = UUID(payload.get("school_id", ""))
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=403,
            detail="Select a school before accessing this resource"
        )

    membership = db.query(SchoolMembership).filter(
        SchoolMembership.user_id == current_user.id,
        SchoolMembership.school_id == school_id,
        SchoolMembership.status == MembershipStatus.ACTIVE
    ).first()

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this school"
        )

    school = db.query(School).filter(
        School.id == school_id,
        School.status == SchoolStatus.ACTIVE,
        School.is_active.is_(True)
    ).first()

    if not school:
        raise HTTPException(
            status_code=403,
            detail="This school is inactive"
        )

    return membership


def require_permission(permission_name: str):
    """
    Require the current school membership to have
    a specific permission through one of its assigned roles.
    """

    def permission_checker(
        membership: SchoolMembership = Depends(
            get_current_membership
        ),
        db: Session = Depends(get_db),
    ):
        has_permission = (
            db.query(Permission.id)
            .join(
                RolePermission,
                RolePermission.permission_id == Permission.id
            )
            .join(
                Role,
                Role.id == RolePermission.role_id
            )
            .join(
                MembershipRole,
                MembershipRole.role_id == Role.id
            )
            .filter(
                MembershipRole.membership_id == membership.id,
                Role.school_id == membership.school_id,
                Permission.name == permission_name,
            )
            .first()
        )

        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission_name}",
            )

        return membership

    return permission_checker