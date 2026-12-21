
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.role import Role, MembershipRole
from app.models.permission import Permission, RolePermission

from app.modules.authorization.permissions import PERMISSION_REGISTRY
from app.modules.authorization.roles import DEFAULT_ROLES


def provision_default_roles(
    db: Session,
    school_id: UUID,
) -> dict[str, Role]:
    """
    Create the default roles and permissions for a school.

    This function does not commit. The caller controls
    the transaction.
    """

    # 1. Create or retrieve all registered permissions.
    permission_map = {}

    for permission_name, description in PERMISSION_REGISTRY:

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

        permission_map[permission_name] = permission

    # 2. Create or retrieve the school's default roles.
    role_map = {}

    for role_key, role_definition in DEFAULT_ROLES.items():

        role = db.query(Role).filter(
            Role.school_id == school_id,
            Role.key == role_key,
        ).first()

        if not role:
            role = Role(
                school_id=school_id,
                name=role_definition["name"],
                key=role_key,
                description=role_definition["description"],
                is_system=True,
            )

            db.add(role)
            db.flush()

        role_map[role_key] = role

        # 3. Determine the permissions for this role.
        configured_permissions = role_definition["permissions"]

        if configured_permissions == "*":
            permission_names = permission_map.keys()
        else:
            permission_names = configured_permissions

        # 4. Assign missing permissions without duplicating existing ones.
        existing_permission_ids = {
            item.permission_id
            for item in db.query(RolePermission).filter(
                RolePermission.role_id == role.id
            ).all()
        }

        for permission_name in permission_names:

            permission = permission_map.get(permission_name)

            if not permission:
                raise ValueError(
                    f"Unknown permission configured: {permission_name}"
                )

            if permission.id in existing_permission_ids:
                continue

            db.add(
                RolePermission(
                    role_id=role.id,
                    permission_id=permission.id,
                )
            )

            existing_permission_ids.add(permission.id)

    db.flush()

    return role_map


def assign_role_to_membership(
    db: Session,
    membership_id: UUID,
    role_id: UUID,
) -> MembershipRole:
    """
    Assign a school role to a membership.

    Verifies that the role belongs to the same school
    as the membership.
    """

    from app.models.membership import SchoolMembership

    membership = db.query(SchoolMembership).filter(
        SchoolMembership.id == membership_id
    ).first()

    if not membership:
        raise ValueError("Membership does not exist")

    role = db.query(Role).filter(
        Role.id == role_id,
        Role.school_id == membership.school_id,
    ).first()

    if not role:
        raise ValueError(
            "Role does not belong to this school"
        )

    existing_assignment = db.query(MembershipRole).filter(
        MembershipRole.membership_id == membership_id,
        MembershipRole.role_id == role_id,
    ).first()

    if existing_assignment:
        return existing_assignment

    assignment = MembershipRole(
        membership_id=membership_id,
        role_id=role_id,
    )

    db.add(assignment)
    db.flush()

    return assignment
