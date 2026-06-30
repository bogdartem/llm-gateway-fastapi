from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas.auth import RegisterRequest, TokenResponse
from app.schemas.user import UserPublic
from app.usecases.auth import AuthUseCase
from app.api.deps import get_auth_usecase, get_current_user_id
from app.core.errors import (DomainException,
                             UserAlreadyExistsException,
                             InvalidCredentialsException,
                             UserNotFoundException)

router = APIRouter(prefix='/auth', tags=['Auth'])


@router.post('/register', response_model=UserPublic,
             status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    usecase: AuthUseCase = Depends(get_auth_usecase)
):
    '''
    Регистрация нового пользователя
    '''
    try:
        user = await usecase.register(request.email, request.password)
        return user
    except UserAlreadyExistsException:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='User with this email already exists'
        )
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=str(e))


@router.post('/login', response_model=TokenResponse)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    usecase: AuthUseCase = Depends(get_auth_usecase)
):
    '''
    OAuth2 логин для получения токена.
    Swagger использует этот эндпоинт для кнопки Authorize.
    Поле username используется как email.
    '''
    try:
        access_token = await usecase.login(
            email=form.username, password=form.password)
        return TokenResponse(access_token=access_token, token_type='bearer')
    except InvalidCredentialsException:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Incorrect email or password',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=str(e))


@router.get('/me', response_model=UserPublic)
async def get_me(
    user_id: int = Depends(get_current_user_id),
    usecase: AuthUseCase = Depends(get_auth_usecase)
):
    '''
    Получение профиля текущего авторизованного пользователя.
    user_id извлекается из токена через зависимость.
    '''
    try:
        profile = await usecase.get_profile(user_id=user_id)
        return profile
    except UserNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='User not found'
        )
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=str(e))
