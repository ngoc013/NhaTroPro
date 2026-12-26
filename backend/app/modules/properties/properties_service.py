from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import(
    ForbiddenError,
    NotFoundError
)

from app.modules.properties.properties_model import Property
from app.modules.properties.properties_schemas import(
    PropertyCreate,
    PropertyUpdate
)

class PropertyService:
    def __init__(self, db: AsyncSession) -> None:
        self.db= db

    async def list_properties(
                    self,
                    *,
                    owner_id: int,
                    skip: int = 0,
                    limit: int =20,
            )-> list[Property]:
                stmt = (
                    select(Property)
                    .where(Property.owner_id == owner_id)
                    .order_by(Property.id.desc())
                    .offset(skip)
                    .limit(limit)
                )   
                result = await self.db.execute(stmt)
                return list(result.scalars().all())

    async def get_property_for_owner(
                    self,
                    *,
                    property_id: int,
                    owner_id: int,
            )-> Property:
                stmt = select(Property).where(Property.id==property_id)
                result = await self.db.execute(stmt)
                prop = result.scalar_one_or_none()
    
                if prop is None:
                    raise NotFoundError("Không tìm thấy dãy trọ id={property_id}")
                if prop.owner_id!=owner_id:
                    raise ForbiddenError("Bạn không có quyền truy cập dãy trọ này")
                return prop

    async def create_property(
                    self,
                    *,
                    owner_id:int,
                    payload:PropertyCreate,
            )-> Property:
                prop = Property(
                    owner_id=owner_id,
                    **payload.model_dump(),
                )
                self.db.add(prop)
                await self.db.commit()
                await self.db.refresh(prop)
                return prop

    async def update_property(
                    self,
                    *,
                    property_id:int,
                    owner_id:int,
                    payload:PropertyUpdate
            )->Property:
                prop = await self.get_property_for_owner(
                    property_id = property_id,
                    owner_id=owner_id
                )
    
                update_data = payload.model_dump(exclude_unset = True)
                for filed, value in update_data.items():
                    setattr(prop,field,value)
                await self.db.commit()
                await self.db.refresh(prop)
                return prop

    async def delete_property(
                    self,
                    *,
                    property_id:int,
                    owner_id:int
            )->None:
                prop= await self.get_property_for_owner(
                    property_id=property_id,
                    owner_id=owner_id
                )
                await self.db.delete(prop)
                await self.db.commit()