from app.core.config import settings
from app.core.errors import TokenDecodeException
from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from jose import jwt
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


def hash_password(password: str) -> str:
    '''
    Хеширует пароль с использованием bcrypt
    '''
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    '''
    Проверяет соответствие пароля хешу.
    '''
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: int,
                        role: str,
                        expires_delta: Optional[timedelta] = None
                        ) -> str:
    '''
    Генерирует JWT токен
    '''
    if expires_delta is None:
        expires_delta = timedelta(
            minutes=settings.jwt.access_token_expire_minutes)
    now = datetime.now(timezone.utc)
    expire = now + expires_delta
    to_encode = {
        'sub': str(user_id),
        'role': role,
        'iat': now,
        'exp': expire
    }
    encoded_jwt = jwt.encode(
        claims=to_encode,
        key=settings.jwt.secret.get_secret_value(),
        algorithm=settings.jwt.alg
    )
    return encoded_jwt


def decode_access_token(token: str) -> dict[str, Any]:
    '''
    Валидирует и декодирует JWT токен
    '''
    try:
        payload = jwt.decode(
            token,
            settings.jwt.secret.get_secret_value(),
            algorithms=[settings.jwt.alg],
            options={'require': ['exp', 'iat', 'sub']}
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise TokenDecodeException('Токен истек')
    except jwt.InvalidSignatureError:
        raise TokenDecodeException('Неверная подпись токена')
    except jwt.DecodeError:
        raise TokenDecodeException('Неверный формат токена')
    except jwt.InvalidTokenError:
        raise TokenDecodeException('Невалидный токен')
