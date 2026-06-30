from typing import Tuple
from app.db.models import User
from app.repositories.users import UserRepository
from app.core.errors import UserAlreadyExistsException, UnauthorizedError, NotFoundError
from app.core.security import hash_password, verify_password, create_access_token


class AuthUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def register(self, email: str, password: str) -> User:
        '''
        Регистрирует нового пользователя
        '''
        existing_user = await self.user_repository.get_by_email(email)
        if existing_user:
            raise UserAlreadyExistsException(
                f'Пользователь с email {email} уже существует')
        password_hash = hash_password(password)
        new_user = User(email=email, password_hash=password_hash)
        created_user = await self.user_repository.create_user(new_user)
        return created_user

    async def login(self, email: str, password: str) -> Tuple[str, User]:
        '''
        Выполняет вход пользователя
        '''
        user = await self.user_repository.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise UnauthorizedError('Неверный email или пароль')
        token = create_access_token(user_id=user.id, role=user.role)
        return token

    def get_profile(self, user_id: int) -> User:
        '''
        Получает профиль пользователя по ID
        '''
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise NotFoundError(f'Пользователь с ID {user_id} не найден')
        return user
