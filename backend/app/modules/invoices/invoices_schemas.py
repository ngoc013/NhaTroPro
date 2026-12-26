from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

InvoiceStatusType = Literal["unpaid", "paid", "overdue", "cancelled"]


class InvoiceBase(BaseModel):
    billing_month: str = Field(..., min_length=1, max_length=255)
    time_finish: datetime | None = None
    total_amount: Decimal = Field(..., ge=0, max_digits=12, decimal_places=2)


class InvoiceCreate(InvoiceBase):
    conid: str = Field(..., min_length=1, max_length=255)
    status: InvoiceStatusType = "unpaid"


class InvoiceUpdate(BaseModel):
    billing_month: str | None = Field(default=None, min_length=1, max_length=255)
    time_finish: datetime | None = None
    total_amount: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    status: InvoiceStatusType | None = None


class InvoiceOut(InvoiceBase):
    model_config = ConfigDict(from_attributes=True)
    inid: str
    conid: str
    status: InvoiceStatusType