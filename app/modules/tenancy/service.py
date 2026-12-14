from uuid import uuid4
from datetime import datetime, timezone
import re

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.school import School
from app.models.user import User
from app.models.membership import (
    SchoolMembership,
    MembershipStatus,
)
from app.models.role import Role, MembershipRole
from app.models.permission import Permission, RolePermission
from app.models.audit_log import AuditLog

from app.schemas.school import SchoolRegistrationRequest
from app.core.security import hash_password


SCHOOL_ADMIN_PERMISSIONS = [
    ("schools.view", "View school details"),
    ("users.view", "View users"),
    ("users.create", "Create users"),
    ("users.update", "Update users"),
    ("users.manage_roles", "Manage user roles"),
    ("students.view", "View students"),
    ("students.create", "Register students"),
    ("students.update", "Update students"),
    ("students.delete", "Delete students"),
    ("staff.view", "View staff"),
    ("staff.manage", "Manage staff"),
    ("academics.view", "View academic information"),
    ("academics.manage", "Manage academic information"),
    ("attendance.view", "View attendance"),
    ("attendance.manage", "Manage attendance"),
    ("assessments.view", "View assessments"),
    ("assessments.manage", "Manage assessments"),
    ("finance.view", "View financial records"),
    ("finance.manage", "Manage financial records"),
    ("reports.view", "View reports"),
    ("audit.view", "View audit logs"),
]



def create_school_registration(
    db: Session,
    data: SchoolRegistrationRequest
):
    normalized_email = str(data.admin_email).lower().strip()

    existing_user = db.query(User).filter(
        func.lower(User.email) == normalized_email
    ).first()

    if existing_user:
        raise ValueError(
            "An account with this email already exists"
        )

    slug_base = re.sub(
        r"[^a-z0-9]+",
        "-",
        data.school_name.lower()
    ).strip("-")

    slug = f"{slug_base}-{uuid4().hex[:8]}"

    try:
        school = School(
            name=data.school_name.strip(),
            slug=slug,
            email=str(data.school_email).lower()
                if data.school_email else None,
            phone=data.school_phone,
            address=data.address,
            country=data.country.strip(),
        )

        db.add(school)
        db.flush()

        user = User(
            email=normalized_email,
            first_name=data.admin_first_name.strip(),
            last_name=data.admin_last_name.strip(),
            hashed_password=hash_password(data.password),
            is_active=True,
            is_verified=False,
            is_platform_admin=False,
        )

        db.add(user)
        db.flush()

        membership = SchoolMembership(
            user_id=user.id,
            school_id=school.id,
            status=MembershipStatus.ACTIVE,
            job_title="School Administrator",
            joined_at=datetime.now(timezone.utc),
        )

        db.add(membership)
        db.flush()

        admin_role = Role(
            school_id=school.id,
            name="School Administrator",
            key="school_admin",
            description="Full administrative access within this school",
            is_system=True,
        )

        db.add(admin_role)
        db.flush()

        for permission_name, description in SCHOOL_ADMIN_PERMISSIONS:

            permission = db.query(Permission).filter(
                Permission.name == permission_name
            ).first()

            if not permission:
                permission = Permission(
                    name=permission_name,
                    description=description,
                )
                db.add(permission)
                db.flush()

            role_permission = RolePermission(
                role_id=admin_role.id,
                permission_id=permission.id,
            )

            db.add(role_permission)

        db.add(
            MembershipRole(
                membership_id=membership.id,
                role_id=admin_role.id,
            )
        )

        db.add(
            AuditLog(
                school_id=school.id,
                user_id=user.id,
                action="school.registered",
                entity_type="school",
                entity_id=str(school.id),
                details={
                    "school_name": school.name,
                    "administrator_email": user.email,
                },
            )
        )

        db.commit()

        db.refresh(school)
        db.refresh(user)

        return school, user

    except Exception:
        db.rollback()
        raise
