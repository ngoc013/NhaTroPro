from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

ContractStatusType = Literal["draft", "active", "expired", "terminated"]


class ContractBase(BaseModel):
    content: str = Field(..., min_length=1)
    time_start: datetime
    time_end: datetime
    deposit: Decimal = Field(..., ge=0, max_digits=12, decimal_places=2)
    room_price: Decimal = Field(..., ge=0, max_digits=12, decimal_places=2)


class ContractCreate(ContractBase):
    rid: str = Field(..., min_length=1, max_length=255)
    tenant_id: str = Field(..., min_length=1, max_length=255)
    status: ContractStatusType = "draft"


class ContractUpdate(BaseModel):
    content: str | None = Field(default=None, min_length=1)
    time_start: datetime | None = None
    time_end: datetime | None = None
    deposit: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    room_price: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    status: ContractStatusType | None = None


class ContractOut(ContractBase):
    model_config = ConfigDict(from_attributes=True)
    conid: str
    rid: str
    tenant_id: str
    status: ContractStatusType