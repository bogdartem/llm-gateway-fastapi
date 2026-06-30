from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from app.core.errors import AuthenticationError, TokenExpiredError, InvalidTokenError
from app.core.config import settings
from app.repositories.users import UserRepository
from app.db.session import AsyncSessionLocal
from app.usecases.auth import AuthUseCase
from app.repositories.chat_messages import MessageRepository  
from app.services.openrouter_client import OpenRouterClient 
from app.usecases.chat import ChatUsecase
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/auth/login')


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    '''
    Зависимость для предоставления сессии базы данных.
    Гарантирует закрытие сессии после запроса.
    '''
    async with AsyncSessionLocal() as db:
        yield db


def decode_jwt_token(token: str) -> dict:
    '''
    Утилита для декодирования токена.
    Может выбрасывать доменные исключения.
    '''
    try:
        payload = jwt.decode(token, settings.jwt.secret.get_secret_value(), algorithms=[settings.jwt.alg])
        return payload
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError('Token has expired')
    except JWTError:
        raise InvalidTokenError('Invalid token')


def get_current_user_id(token: str = Depends(oauth2_scheme)) -> int:
    '''
    Получение ID текущего пользователя
    '''
    try:
        payload = decode_jwt_token(token)
        user_id: Optional[str] = payload.get('sub')

        if user_id is None:
            raise InvalidTokenError('User ID not found in token')

        return int(user_id)

    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={'WWW-Authenticate': 'Bearer'},
        )


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    '''
    Ссоздание репозитория пользователя
    '''
    return UserRepository(session=db)


def get_auth_usecase(user_repo: UserRepository = Depends(get_user_repository)) -> AuthUseCase:
    '''
    Создание usecase авторизации
    '''
    return AuthUseCase(user_repository=user_repo)


def get_message_repository() -> MessageRepository:
    return MessageRepository(db_path=settings.sqlite_path)


def get_openrouter_client() -> OpenRouterClient:
    return OpenRouterClient()


def get_chat_usecase(
    msg_repo: MessageRepository = Depends(get_message_repository),
    llm_client: OpenRouterClient = Depends(get_openrouter_client)
) -> ChatUsecase:
    return ChatUsecase(
        message_repository=msg_repo,
        openrouter_client=llm_client
    )
