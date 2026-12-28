from decimal import Decimal
import uuid

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.properties.properties_model import Property
from app.modules.rooms.rooms_model import Room
from app.modules.rooms.rooms_schemas import RoomCreate, RoomUpdate

SORT_MAP = {
    "price_asc": Room.room_price.asc(),
    "price_desc": Room.room_price.desc(),
    "name_desc": Room.room_name.desc(),
}


def _normalize_status(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    return normalized or None


def _require_authenticated(current_user) -> None:
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Chưa xác thực JWT",
        )


def _required_owner(current_user) -> None:
    _require_authenticated(current_user)
    if getattr(current_user, "role", None) != "owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ chủ trọ mới có quyền thực hiện",
        )


def _get_room(db: Session, room_id: str) -> Room:
    room = db.query(Room).filter(Room.rid == room_id).first()
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy phòng",
        )
    return room


def _is_room_owner(room: Room, current_user) -> bool:
    prop = getattr(room, "property", None)
    return (
        prop is not None
        and getattr(prop, "owner_id", None) == getattr(current_user, "uid", None)
    )


def _is_room_tenant(room: Room, current_user) -> bool:
    uid = getattr(current_user, "uid", None)
    return any(
        getattr(contract, "tenant_id", None) == uid
        for contract in getattr(room, "contracts", [])
    )


def list_rooms(
    db: Session,
    property_id: str | None = None,
    q: str | None = None,
    sort_by: str | None = None,
    current_user=None,
) -> list[Room]:
    _require_authenticated(current_user)
    query = db.query(Room)
    role = getattr(current_user, "role", None)
    uid = getattr(current_user, "uid", None)

    if role == "owner":
        query = query.join(Room.property).filter_by(owner_id=uid)
    elif role == "tenant":
        query = query.join(Room.contracts).filter_by(tenant_id=uid).distinct()
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vai trò không hợp lệ",
        )

    if property_id:
        query = query.filter(Room.pid == property_id)
    if q:
        query = query.filter(Room.room_name.ilike(f"%{q}%"))

    order_clause = SORT_MAP.get(sort_by, Room.room_name.asc())
    return query.order_by(order_clause).all()


def get_room_detail(db: Session, room_id: str, current_user=None) -> Room:
    _require_authenticated(current_user)
    room = _get_room(db, room_id)

    role = getattr(current_user, "role", None)
    if role == "owner" and _is_room_owner(room, current_user):
        return room
    if role == "tenant" and _is_room_tenant(room, current_user):
        return room

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Bạn không có quyền xem phòng này",
    )


def create_room(db: Session, payload: RoomCreate, current_user=None) -> Room:
    _required_owner(current_user)
    if payload.area is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="area là bắt buộc ở bảng rooms",
        )

    prop = db.query(Property).filter(Property.pid == payload.pid).first()
    if not prop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy khu trọ",
        )
    if getattr(prop, "owner_id", None) != getattr(current_user, "uid", None):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không sở hữu khu trọ này",
        )

    room = Room(
        rid=str(uuid.uuid4()),
        pid=payload.pid,
        room_name=payload.room_name,
        room_price=Decimal(str(payload.room_price)),
        area=Decimal(str(payload.area)),
        max_occupants=payload.max_occupants,
        status=_normalize_status(payload.status) or "available",
    )

    db.add(room)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Trùng tên phòng trong khu trọ",
        ) from exc

    db.refresh(room)
    return room


def update_room(
    db: Session,
    room_id: str,
    payload: RoomUpdate,
    current_user=None,
) -> Room:
    _required_owner(current_user)
    room = _get_room(db, room_id)
    if not _is_room_owner(room, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không sở hữu khu trọ này",
        )

    data = payload.model_dump(exclude_unset=True)
    if "room_name" in data and data["room_name"] is not None:
        room.room_name = data["room_name"]
    if "room_price" in data and data["room_price"] is not None:
        room.room_price = Decimal(str(data["room_price"]))
    if "area" in data and data["area"] is not None:
        room.area = Decimal(str(data["area"]))
    if "max_occupants" in data and data["max_occupants"] is not None:
        room.max_occupants = data["max_occupants"]
    if "status" in data:
        normalized = _normalize_status(data["status"])
        if normalized is not None:
            room.status = normalized

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Trùng tên phòng trong khu trọ",
        ) from exc

    db.refresh(room)
    return room


def delete_room(db: Session, room_id: str, current_user=None) -> None:
    _required_owner(current_user)
    room = _get_room(db, room_id)
    if not _is_room_owner(room, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không sở hữu khu trọ này",
        )

    db.delete(room)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Không thể xóa phòng vì đang có dữ liệu liên quan",
        ) from exc