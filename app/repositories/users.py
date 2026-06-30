from app.db.models import User
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select


class UserRepository:
    '''
    Репозиторий для работы с данными пользователей
    '''

    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session

    async def get_by_id(self, user_id: int) -> Optional[User]:
        '''
        Получает пользователя по ID
        '''
        return await self._session.get(User, user_id)

    async def get_by_email(self, email: str) -> Optional[User]:
        '''
        Получает пользователя по email.
        '''
        query = select(User).filter(User.email == email)
        result = await self._session.execute(query)
        return result.scalars().first()

    async def create_user(self, user: User) -> User:
        '''
        Создает нового пользователя
        '''
        self._session.add(user)
        await self._session.commit()
        await self._session.refresh(user)
        return user
