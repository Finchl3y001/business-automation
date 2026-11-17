from datetime import UTC, datetime

from pydantic import EmailStr
from sqlmodel import Field, Relationship, SQLModel

from .schemas import MembershipBase, OrganizationBase, UserBase, WorkflowBase


class Membership(MembershipBase, table=True):
    # SQLModel normally generates table name based on the model but you can explicitly configure as below
    __tablename__ = "memberships"

    id: int | None = Field(default = None, primary_key = True)
    # foreign key references the table's attribute eg users.id(the id in 'users' table)
    user_id: int = Field(default=None, foreign_key="users.id")
    organization_id: int = Field(default=None, foreign_key="organizations.id")

    #created_at: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class User(UserBase, table = True):
    __tablename__ = "users"

    id: int | None = Field(default = None, primary_key = True)
    #DB level unique constraints
    username: str = Field(unique=True, index=True)
    email: EmailStr = Field(unique=True, index=True)
    password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
   #created_at: datetime = Field(default_factory=datetime.utcnow)

    is_verified: bool = Field(default=False)
    is_active: bool = Field(default=True)

    organizations: list["Organization"] = Relationship(back_populates="users", link_model=Membership)

class Organization(OrganizationBase, table=True):
    __tablename__ = "organizations"

    id: int | None = Field(default = None, primary_key = True)
    name: str = Field(unique=True, index = True)
    #More recommended format for created_at(deprecated tho)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    # Mimics the deprecated version without throwing errors
    #created_at: datetime = Field(default_factory=lambda: datetime.now(UTC).replace(tzinfo=None))

    users: list["User"] = Relationship(back_populates="organizations", link_model=Membership)


class PasswordResetToken(SQLModel, table = True):
    __tablename__ = "password_reset_tokens"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index = True)
    token_hash: str = Field(unique=True, index=True)
    expires_at: datetime
    used: bool = Field(default=False)


class EmailVerificationToken(SQLModel, table=True):
    __tablename__ = "email_verification_tokens"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    token_hash: str = Field(unique=True, index=True)
    expires_at: datetime
    used: bool = Field(default=False)


class Workflow(WorkflowBase, table=True):
    __tablename__ = "workflows"

    id: int | None = Field(default=None, primary_key=True)
    organization_id: int = Field(foreign_key="organizations.id", index=True)
    name: str = Field(unique=True, index=True)
    description: str | None = None
    is_active: bool = Field(default=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column_kwargs={"onupdate": lambda: datetime.now(UTC)},
    )



'''
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Relationship

class Organization(SQLModel, table=True):
    __tablename__ = "organizations"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True)
    
    # --- New Core Fields ---
    #Identity and routing
    slug: str = Field(unique=True, index=True) # url friendly version of the name eg acme-corp
    logo_url: str | None = Field(default=None) # link to the org's branding assetr stored in cloud storage eg AWS S3
    
    #Multi tenancy and access control
    domain: str | None = Field(default=None, index=True) # corporate email domain eg @acme.com
    is_active: bool = Field(default=True) # can be used to lock out associated users without deleting data
    
    #Subscription and billing(SaaS frameworks)
    plan_tier: str = Field(default="free") # e.g., free, pro, enterprise
    stripe_customer_id: str | None = Field(default=None, index=True)
    
    # --- Lifecycle & Audit ---
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)} # Auto-updates on database write
    )

    users: list["User"] = Relationship(back_populates="organizations", link_model=Membership)

'''

'''
## Another way to write the database models: Note the diff in the link model (Membership)
from sqlmodel import SQLModel, Field, Relationship


class UserBase(SQLModel):
    email: str
    password_hash: str
    created_at: str


class User(UserBase, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)

    memberships: list["Membership"] = Relationship(
        back_populates="user"
    )


class OrganizationBase(SQLModel):
    name: str
    created_at: str


class Organization(OrganizationBase, table=True):
    __tablename__ = "organizations"

    id: int | None = Field(default=None, primary_key=True)

    memberships: list["Membership"] = Relationship(
        back_populates="organization"
    )


class MembershipBase(SQLModel):
    role: str


class Membership(MembershipBase, table=True):
    __tablename__ = "memberships"

    id: int | None = Field(default=None, primary_key=True)

    user_id: int = Field(foreign_key="users.id")

    organization_id: int = Field(foreign_key="organizations.id")

    user: User = Relationship(back_populates="memberships")

    organization: Organization = Relationship(back_populates="memberships")
'''