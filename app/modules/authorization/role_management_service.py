
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.membership import (
    SchoolMembership,
    MembershipStatus,
)
from app.models.role import Role, MembershipRole
from app.models.permission import Permission


def list_school_roles(db: Session, school_id: UUID):
    return (
        db.query(Role)
        .filter(Role.school_id == school_id)
        .order_by(Role.name.asc())
        .all()
    )


def list_permissions(db: Session):
    return (
        db.query(Permission)
        .order_by(Permission.name.asc())
        .all()
    )


def get_membership_roles(
    db: Session,
    school_id: UUID,
    membership_id: UUID,
):
    membership = (
        db.query(SchoolMembership)
        .filter(
            SchoolMembership.id == membership_id,
            SchoolMembership.school_id == school_id,
        )
        .first()
    )

    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membership not found.",
        )

    return membership.membership_roles


def assign_membership_role(
    db: Session,
    school_id: UUID,
    membership_id: UUID,
    role_id: UUID,
):
    membership = (
        db.query(SchoolMembership)
        .filter(
            SchoolMembership.id == membership_id,
            SchoolMembership.school_id == school_id,
        )
        .first()
    )

    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membership not found.",
        )

    role = (
        db.query(Role)
        .filter(
            Role.id == role_id,
            Role.school_id == school_id,
        )
        .first()
    )

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found in this school.",
        )

    existing = (
        db.query(MembershipRole)
        .filter(
            MembershipRole.membership_id == membership_id,
            MembershipRole.role_id == role_id,
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This role is already assigned.",
        )

    assignment = MembershipRole(
        membership_id=membership_id,
        role_id=role_id,
    )

    try:
        db.add(assignment)
        db.commit()
        db.refresh(assignment)

        return assignment

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This role assignment already exists.",
        )

    except Exception:
        db.rollback()
        raise


def remove_membership_role(
    db: Session,
    school_id: UUID,
    membership_id: UUID,
    role_id: UUID,
    actor_membership_id: UUID,
):
    # Verify target membership belongs to this school.
    target_membership = (
        db.query(SchoolMembership)
        .filter(
            SchoolMembership.id == membership_id,
            SchoolMembership.school_id == school_id,
        )
        .first()
    )

    if not target_membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membership not found.",
        )

    # Verify acting administrator belongs to this school.
    actor_membership = (
        db.query(SchoolMembership)
        .filter(
            SchoolMembership.id == actor_membership_id,
            SchoolMembership.school_id == school_id,
            SchoolMembership.status == MembershipStatus.ACTIVE,
        )
        .first()
    )

    if not actor_membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acting membership is invalid or inactive.",
        )

    # Verify role belongs to this school.
    role = (
        db.query(Role)
        .filter(
            Role.id == role_id,
            Role.school_id == school_id,
        )
        .first()
    )

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found in this school.",
        )

    # Verify assignment exists.
    assignment = (
        db.query(MembershipRole)
        .filter(
            MembershipRole.membership_id == membership_id,
            MembershipRole.role_id == role_id,
        )
        .first()
    )

    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role assignment not found.",
        )

    if role.key == "school_admin":

        # Prevent an administrator from removing their own
        # administrator privileges through this endpoint.
        if actor_membership_id == membership_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot remove your own school administrator role.",
            )

        # Count all active school administrators.
        admin_count = (
            db.query(MembershipRole)
            .join(
                SchoolMembership,
                SchoolMembership.id == MembershipRole.membership_id,
            )
            .filter(
                MembershipRole.role_id == role_id,
                SchoolMembership.school_id == school_id,
                SchoolMembership.status == MembershipStatus.ACTIVE,
            )
            .count()
        )

        if admin_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove the last active school administrator.",
            )

    try:
        db.delete(assignment)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise
