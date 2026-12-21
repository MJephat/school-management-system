from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import (
    get_current_membership,
    require_permission,
)

from app.modules.authorization import role_management_service
from app.modules.authorization.schemas import (
    RoleResponse,
    PermissionResponse,
    MembershipRoleResponse,
    AssignRoleRequest,
    RoleAssignmentResponse,
    RemoveRoleResponse,
)

router = APIRouter(prefix="/authorization", tags=["Authorization"])


@router.get("/roles", response_model=list[RoleResponse])
def get_roles(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("users.view")),
):
    return role_management_service.list_school_roles(
        db,
        membership.school_id,
    )


@router.get("/permissions", response_model=list[PermissionResponse])
def get_permissions(
    db: Session = Depends(get_db),
    membership=Depends(require_permission("users.manage_roles")),
):
    return role_management_service.list_permissions(db)


@router.get(
    "/memberships/{membership_id}/roles",
    response_model=MembershipRoleResponse,
)
def get_membership_roles(
    membership_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("users.view")),
):
    roles = role_management_service.get_membership_roles(
        db,
        membership.school_id,
        membership_id,
    )

    return {
        "membership_id": membership_id,
        "roles": [item.role for item in roles],
    }


@router.post(
    "/memberships/{membership_id}/roles",
    response_model=RoleAssignmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def assign_role(
    membership_id: UUID,
    data: AssignRoleRequest,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("users.manage_roles")),
):
    role_management_service.assign_membership_role(
        db,
        membership.school_id,
        membership_id,
        data.role_id,
    )

    return {
        "message": "Role assigned successfully.",
        "membership_id": membership_id,
        "role_id": data.role_id,
    }



@router.delete(
    "/memberships/{membership_id}/roles/{role_id}",
    response_model=RemoveRoleResponse,
)
def remove_role(
    membership_id: UUID,
    role_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_permission("users.manage_roles")),
):
    role_management_service.remove_membership_role(
        db,
        membership.school_id,
        membership_id,
        role_id,
        actor_membership_id=membership.id,
    )

    return {
        "message": "Role removed successfully.",
        "membership_id": membership_id,
        "role_id": role_id,
    }
