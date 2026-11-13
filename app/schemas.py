from datetime import datetime
from enum import Enum

from pydantic import EmailStr
from sqlmodel import Field, SQLModel


class MembershipBase(SQLModel):
    role: str


class MemberRole(str, Enum):
    ADMIN = "admin"
    MEMBER = "member"
    OWNER = "owner"
    SUPERADMIN = "super_admin"


class MembershipCreate(SQLModel):
    user_id: int
    organization_id: int
    role: MemberRole = Field(default=MemberRole.MEMBER, description="owner, admin, member")


class MembershipUpdate(SQLModel):
    role: str | None = None


class MembershipResponse(MembershipBase):
    id: int
    user_id: int
    organization_id: int
    created_at: datetime


class UserBase(SQLModel):
    username: str
    email: EmailStr


class UserCreate(SQLModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserUpdate(SQLModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8)


class UserResponse(UserBase):
    id: int
    created_at: datetime


class OrganizationBase(SQLModel):
    name: str


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(SQLModel):
    name: str | None = None


class OrganizationResponse(OrganizationBase):
    id: int
    created_at: datetime


class TokenResponse(SQLModel):
    access_token: str
    token_type: str = "bearer"


class ResetPasswordSchema(SQLModel):
    token: str
    new_password: str = Field(..., min_length=8)


class WorkflowCreate(SQLModel):
    name: str
    description: str | None = None
    is_active: bool = True


class WorkflowUpdate(SQLModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None