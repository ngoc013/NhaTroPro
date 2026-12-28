from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

RoomStatusType = Literal['available','occupied','maintenance']

class RoomBase(BaseModel):
    room_name: str = Field(...,min_length=1,max_length = 255)
    room_price: Decimal =Field(...,ge=0,max_digits=12,decimal_places=2)
    max_occupants: int = Field(...,ge=1)
    area: Decimal|None= Field(default= None, gt = 0)

class RoomCreate(RoomBase):
    pid:str= Field(...,min_length=1,max_length=255)
    status: RoomStatusType = "avaiable"

class RoomUpdate(BaseModel):
    pid:str|None = Field(default=None,max_length=255)
    room_name:str|None= Field(default=None,min_length=1, max_length=255)
    room_price: Decimal|None = Field(default=None,ge=0,max_digits=12,decimal_places=2)
    max_occupants:int|None = Field(default=None,ge=1)
    status:RoomStatusType|None=None
    area:Decimal|None=Field(default=None,ge=0)  

class RoomOut(RoomBase):
    model_config=ConfigDict(from_attributes=True)
    rid:str
    pid:str
    status: RoomStatusType