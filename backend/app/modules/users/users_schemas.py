from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

UserRoleType = Literal["owner", "tenant"]

class UserBase(BaseModel):
    email: EmailStr | None = None
    sdt: str | None = Field(default= None, max_length=255)
    user_name: str = Field(...,min_length=1, max_length=255)

class UserCreate(UserBase):
    uid:str = Field(...,min_length=1, max_length=255)
    role: UserRoleType = "tenant"
    status: bool = True

class UserUpdate(BaseModel):
    sdt:str|None = Field(default=None, max_length=255)
    email:EmailStr|None=None
    user_name:str|None = Field(default=None,max_length=255)
    role:UserRoleType|None=None
    status:bool|None=None

class UserOut(UserBase):
    model_config = ConfigDict(from_attributes=True)
    uid:str
    role:UserRoleType
    status:bool