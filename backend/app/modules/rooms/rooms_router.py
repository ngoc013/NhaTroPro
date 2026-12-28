from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.modules.rooms import rooms_service
from app.modules.rooms.rooms_schemas import (
    RoomCreate,
    RoomOut,
    RoomUpdate,
)

router = APIRouter(
    prefix="/rooms",
    tags=["Rooms"],
)


@router.get(
    "",
    response_model=list[RoomOut],
    status_code=status.HTTP_200_OK,
)
def get_rooms(
    property_id: str | None = Query(default=None),
    q: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return rooms_service.list_rooms(
        db=db,
        property_id=property_id,
        q=q,
        sort_by=sort_by,
        current_user=current_user,
    )


@router.post(
    "",
    response_model=RoomOut,
    status_code=status.HTTP_201_CREATED,
)
def create_room_endpoint(
    payload: RoomCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return rooms_service.create_room(
        db=db,
        payload=payload,
        current_user=current_user,
    )


@router.get(
    "/{room_id}",
    response_model=RoomOut,
    status_code=status.HTTP_200_OK,
)
def get_room_detail_endpoint(
    room_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return rooms_service.get_room_detail(
        db=db,
        room_id=room_id,
        current_user=current_user,
    )


@router.patch(
    "/{room_id}",
    response_model=RoomOut,
    status_code=status.HTTP_200_OK,
)
def update_room_endpoint(
    room_id: str,
    payload: RoomUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return rooms_service.update_room(
        db=db,
        room_id=room_id,
        payload=payload,
        current_user=current_user,
    )


@router.delete(
    "/{room_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_room_endpoint(
    room_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    rooms_service.delete_room(
        db=db,
        room_id=room_id,
        current_user=current_user,
    )
    return None