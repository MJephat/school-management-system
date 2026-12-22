from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RoleResponse(BaseModel):
    id: UUID
    name: str
    key: str
    description: str | None = None
    is_system: bool

    model_config = ConfigDict(from_attributes=True)


class PermissionResponse(BaseModel):
    id: UUID
    name: str

    model_config = ConfigDict(from_attributes=True)


class MembershipRoleResponse(BaseModel):
    membership_id: UUID
    roles: list[RoleResponse]


class AssignRoleRequest(BaseModel):
    role_id: UUID


class RoleAssignmentResponse(BaseModel):
    message: str
    membership_id: UUID
    role_id: UUID


class RemoveRoleResponse(BaseModel):
    message: str
    membership_id: UUID
    role_id: UUID