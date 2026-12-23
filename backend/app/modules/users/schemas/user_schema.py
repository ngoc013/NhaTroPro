from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class RegisterIn(BaseModel):
    role: Literal["owner", "tenant"]
    user_name: str | None = Field(default=None, max_length=255)
class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    uid: str
    email: str | None
    user_name: str | None
    role: str
    status: bool