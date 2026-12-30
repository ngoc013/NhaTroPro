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

    @model_validator(mode="after")
    def check_contact(self) -> "UserCreate":
        email = self.email.strip() if isinstance(self.email, str) else self.email
        sdt = self.sdt.strip() if isinstance(self.sdt, str) else self.sdt
        if not email and not sdt:
            raise ValueError("Cần có email hoặc sdt")
        return self


class TenantCreateRequest(UserBase):
    password: str = Field(min_length=6, max_length=255)

    @model_validator(mode="after")
    def check_contact(self) -> "TenantCreateRequest":
        email = self.email.strip() if isinstance(self.email, str) else self.email
        sdt = self.sdt.strip() if isinstance(self.sdt, str) else self.sdt
        if not email and not sdt:
            raise ValueError("Cần có email hoặc sdt")
        return self


class UserUpdate(BaseModel):
    sdt: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = None
    user_name: str | None = Field(default=None, max_length=255)
    avatar_url: str | None = Field(default=None, max_length=500)


class UserOut(UserBase):
    model_config = ConfigDict(from_attributes=True)
    uid: str
    role: UserRoleType
    status: bool

class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
    email: EmailStr | None = None
    sdt: str | None = Field(default=None, min_length=8, max_length=20)
    password: str = Field(min_length=8, max_length=128)

    @model_validator(mode="after")
    def require_email_or_sdt(self):
        if not self.email and not self.sdt:
            raise ValueError("Cần nhập ít nhất email hoặc sdt")
        return self
    
class LoginRequest(BaseModel):
    identifier: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=255)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(min_length=1, max_length=255)
    new_password: str = Field(min_length=6, max_length=255)

    @model_validator(mode="after")
    def check_new_password(self) -> "ChangePasswordRequest":
        if self.old_password == self.new_password:
            raise ValueError("Mật khẩu mới phải khác mật khẩu hiện tại")
        return self