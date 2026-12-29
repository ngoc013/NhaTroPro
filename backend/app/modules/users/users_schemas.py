from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

UserRoleType = Literal["owner", "tenant"]


class UserBase(BaseModel):
    email: EmailStr | None = None
    sdt: str | None = Field(default=None, max_length=255)
    user_name: str | None = Field(default=None, max_length=255)
    avatar_url: str | None = Field(default=None, max_length=500)


class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=255)
    role: UserRoleType = "tenant"
    status: bool = True

    @model_validator(mode="after")
    def check_contact(self) -> "UserCreate":
        if not self.email and not self.sdt:
            raise ValueError("Cần có email hoặc sdt")
        return self


class UserUpdate(BaseModel):
    sdt: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = None
    user_name: str | None = Field(default=None, max_length=255)
    avatar_url: str | None = Field(default=None, max_length=500)
    role: UserRoleType | None = None
    status: bool | None = None


class UserOut(UserBase):
    model_config = ConfigDict(from_attributes=True)
    uid: str
    role: UserRoleType | None = None
    status: bool

class ChangePasswordRequest(BaseModel):
    old_password: str = Field(min_length=1, max_length=255)
    new_password: str = Field(min_length=6, max_length=255)

    @model_validator(mode="after")
    def check_new_password(self) -> "ChangePasswordRequest":
        if self.old_password == self.new_password:
            raise ValueError("Mật khẩu mới phải khác mật khẩu hiện tại")
        return self