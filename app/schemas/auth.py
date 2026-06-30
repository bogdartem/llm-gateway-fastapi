from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    '''
    Схема для регистрации нового пользователя
    '''
    email: EmailStr = Field(
        ...,
        description='Валидный email пользователя'
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=50,
        description='Пароль должен содержать от 8 до 50 символов'
    )

    class Config:
        json_schema_extra = {
            'example': {
                'email': 'user@example.com',
                'password': 'password1234'
            }
        }


class TokenResponse(BaseModel):
    '''
    Схема OAuth2
    '''
    access_token: str = Field(..., description='JWT токен доступа')
    token_type: str = Field(
        default='bearer',
        description='Тип токена, обычно "bearer"'
    )

    class Config:
        json_schema_extra = {
            'example': {
                'access_token': 'qwerrtyuiooppasdfghhjkl',
                'token_type': 'bearer'
            }
        }
