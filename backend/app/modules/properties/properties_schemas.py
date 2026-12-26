from pydantic import BaseModel, ConfigDict, Field


class PropertyBase(BaseModel):
    pro_name: str = Field(..., min_length=1, max_length=255)
    address: str = Field(..., min_length=1, max_length=255)


class PropertyCreate(PropertyBase):
    owner_id: str = Field(..., min_length=1, max_length=255)


class PropertyUpdate(BaseModel):
    pro_name: str | None = Field(default=None, min_length=1, max_length=255)
    address: str | None = Field(default=None, min_length=1, max_length=255)
    owner_id: str | None = Field(default=None, min_length=1, max_length=255)


class PropertyOut(PropertyBase):
    model_config = ConfigDict(from_attributes=True)
    pid: str
    owner_id: str