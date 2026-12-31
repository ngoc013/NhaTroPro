from datetime import date
from pydantic import BaseModel,Field

class ContractIn(BaseModel):
    room_id : str
    tenant_id: str
    start_date : date
    end_date : date
    deposit : int = Field(gt=0)
    occupant_count : int = Field(default=1,ge = 1)
    terms : list[str] = []

class ExtendIn(BaseModel):
    new_end_date : date

class CheckoutIn (BaseModel):
    checkout_date : date
    deducation : int = Field(default=0,ge=0)
    note : str = Field(default=None, max_length=500)

class ContractOut(BaseModel):
    contract_id : str
    room_id : str
    room_name : str
    tenant_id : str
    tenant_name : str
    tenant_phone : str | None
    start_date : date
    end_date : date | None
    room_price : int
    deposit : int
    occupant_count : int
    terms : list[str]
    status : str
    checkout_date : date | None
    deduction : int | None
    refund_amount : int | None 