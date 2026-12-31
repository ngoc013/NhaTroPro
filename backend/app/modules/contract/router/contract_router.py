from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.contract.schemas.contract_schema import (CheckoutIn,
                                                          ContractIn,
                                                          ContractOut,
                                                          ExtendIn)
from app.modules.contract.service import contract_service as service
from app.modules.users.users_model import User
from app.core.security import get_current_user

router = APIRouter(prefix="/contracts",tags=["contracts"])

@router.get("",response_model=list[ContractOut])
def list_all(status: str | None = None,
             user: User = Depends(get_current_user),
             db: Session = Depends(get_db)):
    return service.list_contracts(db,user,status)

@router.get("/{contract_id}",response_model=ContractOut)
def detail(contract_id: str,
           user: User = Depends(get_current_user),
           db:Session = Depends(get_db)):
    return service.get_contract(db,user,contract_id)

@router.patch("/{contract_id}/extend",response_model=ContractOut)
def extend(contract_id : str,body : ExtendIn,
           user: User = Depends(get_current_user),
           db:Session = Depends(get_db)):
    return service.extend_contract(db,user,contract_id,body.new_end_date)

@router.post("",response_model = ContractOut, status_code=201)
def create(body: ContractIn, user: User = Depends(get_current_user),
           db : Session = Depends(get_db)):
    return service.create_contract(db,user,body)

@router.post("/{contract_id}/checkout",response_model=ContractOut)
def checkout(contract_id : str, body : CheckoutIn,
          user: User = Depends(get_current_user),
          db : Session = Depends(get_db)):
    return service.checkout_contract(db,user,contract_id,body)