from sqlmodel import SQLModel, Field, Relationship
#from datetime import datetime

class MembershipBase(SQLModel):
    role: str # admin, user, member

class Membership(MembershipBase, table=True):
    # SQLModel normally generates table name based on the model but you can explicitly configure as below
    __tablename__ = "memberships"

    id: int = Field(default = None, primary_key = True)
    # foreign key references the table's attribute eg users.id(the id in 'users' table)
    user_id: int = Field(default=None, foreign_key="users.id")
    organization_id: int = Field(default=None, foreign_key="organizations.id")

    created_at: str
    #created_at: datetime = Field(default_factory=datetime.utcnow)


class UserBase(SQLModel):
    email: str
    password_hash: str
    created_at: str

class User(UserBase, table = True):
    __tablename__ = "users"

    id: int | None = Field(default = None, primary_key = True)

    organizations: list["Organization"] = Relationship(back_populates="users", link_model=Membership)


class OrganizationBase(SQLModel):
    name: str
    created_at: str

class Organization(OrganizationBase, table=True):
    __tablename__ = "organizations"

    id: int = Field(default = None, primary_key = True)

    users: list["User"] = Relationship(back_populates="organizations", link_model=Membership)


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