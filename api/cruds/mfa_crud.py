from datetime import datetime, timedelta
from sqlalchemy import delete, func, select
from cruds.base_crud import BaseCRUD
from models.user_models import MFACode, User


class MFACRUD(BaseCRUD):
    async def create_mfa_code(self, user: User, code: int, expires_at: datetime) -> MFACode:
        mfa_code = await self.create(MFACode(
            user_id=user.id,
            code=code,
            expires_at=expires_at
        ))
        return mfa_code

    async def clear_expired_mfa_codes(self) -> None:
        query = await self.db.execute(
            delete(MFACode).where(MFACode.expires_at < func.now())
        )
        await self.db.commit()
        return query.rowcount

    async def user_has_mfa_code(self, user: User) -> bool:
        query = await self.db.execute(
            select(MFACode).where(
                MFACode.user_id == user.id,
                MFACode.expires_at > func.now()
            )
        )
        return query.scalars().first() is not None

    async def get_mfa_code(self, user: User, code: int) -> MFACode | None:
        query = await self.db.execute(
            select(MFACode).where(
                MFACode.user_id == user.id,
                MFACode.code == code
            )
        )
        return query.scalars().first()
