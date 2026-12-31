import uuid
from datetime import datetime,date,timedelta,timezone
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select,text
from app.modules.contract.model.contract import Contract
from app.modules.contract.schemas.contract_schema import(CheckoutIn,
                                                         ContractIn,
                                                         ContractOut)
from app.modules.properties.properties_model import Property
from app.modules.users.users_model import User
from app.modules.rooms.rooms_model import Room

VN = timezone(timedelta(hours=7))

def error(status : int,code : str,message: str) -> HTTPException:
    return HTTPException(status,{"code":code,"message" : message})

def to_datetime(d:date) -> datetime:
    return datetime(d.year,d.month,d.day,tzinfo=VN)

def to_date(dt:datetime | None) -> date | None:
    return dt.astimezone(VN).date() if dt else None

def required_owner(user : User) -> None:
    if user.role != "owner":
        raise error(403,"FORBIDDEN","Chỉ chủ trọ mới được thực hiện")

def visible_contract(user: User):
    query = (select(Contract,Room,User)
            .join(Room,Room.rid == Contract.rid)
            .join(Property,Property.pid == Room.pid)
            .join(User,User.uid == Contract.tenant_id)
    )
    if user.role == "owner":
        return query.where(Property.owner_id == user.uid)
    return query.where(Contract.tenant_id == user.uid)

def to_out(contract: Contract, room: Room, tenant: User) -> ContractOut:
    money = lambda v: None if v is None else int(v)
    return ContractOut(
        contract_id= contract.conid,
        room_id= room.rid,
        room_name=room.room_name,
        tenant_id= contract.tenant_id,
        tenant_name=tenant.user_name,
        tenant_phone=tenant.sdt,
        start_date=to_date(contract.time_start),
        end_date=to_date(contract.time_end),
        room_price=int(contract.room_price),
        deposit=int(contract.deposit),
        occupant_count=contract.occupant_count,
        terms=contract.content.split("\n") if contract.content else [],
        status=contract.status,
        checkout_date=contract.checkout_date,
        deduction=money(contract.deduction),
        refund_amount=money(contract.refund_amount)
    )

def list_contracts(db: Session, user: User, status: str | None) -> list[ContractOut]:
    query = visible_contract(user).order_by(Contract.time_start.desc())
    if status:
        query = query.where(Contract.status == status)
    return [to_out(*row) for row in db.execute(query).all()]

def get_contract(db:Session, user:User, contract_id:str) -> ContractOut:
    query = visible_contract(user).where(Contract.conid == contract_id)
    row = db.execute(query).first()
    if row is None:
        raise error(404,"CONTRACT_NOT_FOUND","Không tìm thấy hợp đồng")
    return to_out(*row)

def create_contract(db: Session,owner : User,data: ContractIn) -> ContractOut:
    required_owner(owner)
    if data.end_date <= data.start_date:
        raise error(400,"INVALID","Ngày kết thúc phải sau ngày bắt đầu")
    room = db.scalar(select(Room)
                     .join(Property,Property.pid == Room.pid)
                     .where(Room.rid == data.room_id, Property.owner_id == owner.uid)
                     .with_for_update(of = Room)
                     )
    if room is None:
        raise error(404,"ROOM_NOT_FOUND","Phòng không tồn tại")
    if data.occupant_count > room.max_occupants:
        raise error(400,"OCUPANT_LIMIT_EXEEDED","Số người ở vượt quá giới hạn")
    active = db.scalar(select(Contract).where(Contract.rid == room.rid,Contract.status == "active"))
    if active:
        raise error(400,"ROOM_OCCUPID","Phòng đang có hợp đồng thuê")
    contract = Contract(
        conid = str(uuid.uuid4().hex),
        rid =  room.rid,
        tenant_id = data.tenant_id,
        content = "\n".join(data.terms),
        time_start = to_datetime(data.start_date),
        time_end = to_datetime(data.end_date),
        deposit = data.deposit,
        room_price = room.room_price,
        status = "active",
        occupant_count = data.occupant_count,
    )
    room.status = "occupied"
    db.add(contract)
    db.commit()
    return get_contract(db,owner,contract.conid)

def lock_active(db:Session,owner:User, contract_id :str) -> Contract:
    required_owner(owner)
    contract = db.scalar(select(Contract)
                         .join(Room,Room.rid == Contract.rid)
                         .join(Property,Property.pid == Room.pid)
                         .where(Contract.conid == contract_id, Property.owner_id == owner.uid)
                         .with_for_update(of=Contract))
    if contract is None:
        raise error(404,"CONTRACT_NOT_FOUND","Không tìm thấy hợp đồng")
    if contract.status != "active":
        raise error(400,"CONTRACT_ENDED","Hợp đồng không còn hiệu lực")
    return contract

def extend_contract(db:Session,owner: User, contract_id: str,new_end_date : date) -> ContractOut:
    contract = lock_active(db,owner,contract_id)
    if new_end_date <= to_date(contract.time_end):
        raise error(400,"INVALID_DATE","Ngày kết thúc mới phải sau ngày kết thúc cũ")
    contract.time_end = to_datetime(new_end_date)
    db.commit()
    return get_contract(db,owner,contract.conid)

def checkout_contract(db:Session,owner : User,contract_id : str,data: CheckoutIn) -> ContractOut:
    contract = lock_active(db,owner,contract_id)
    if data.checkout_date <= to_date(contract.time_start):
        raise error(400,"INVALID_DATE","Ngày trả phòng phải sau ngày bắt đầu")
    unpaid = db.execute(
        text("select count(*) from invoices "
             "where conid = :id and status <>'paid'"),
             {"id":contract.conid}
    ).scalar()
    if unpaid:
        raise error(409,"UNPAID_INVOICE",f"Hợp đồng còn {unpaid} hóa đơn chưa thanh toán")
    if data.deducation > contract.deposit or data.deducation < 0:
        raise error(409,"INVALID_DEDUCATION","Tiền khấu trừ không hợp lệ")
    contract.status = "ended"
    contract.checkout_date = data.checkout_date
    contract.deduction = data.deducation
    contract.refund_amount = contract.deposit - contract.deduction
    contract.checkout_note = data.note
    db.get(Room,contract.rid).status = "available"
    db.commit()
    return get_contract(db,owner,contract_id)