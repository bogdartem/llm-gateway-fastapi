import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, status
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.api.routes_auth import router as auth_router
from app.api.routes_chat import router as chat_router

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    '''
    Управление жизненным циклом приложения.
    Здесь выполняется код при запуске (startup) и завершении (shutdown).
    '''
    logger.info('Starting application startup sequence...')
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        logger.info('Database tables created/verified successfully.')
    except Exception as e:
        logger.error(f'Failed to create database tables: {e}')
        raise

    yield

    logger.info('Shutting down application...')
    await engine.dispose()


def create_app() -> FastAPI:
    '''
    Фабрика приложения. Собирает экземпляр FastAPI и подключает инфраструктуру
    '''
    app = FastAPI(
        title=settings.app_name,
        description='API Service',
        version='1.0.0',
        lifespan=lifespan,
    )

    app.include_router(auth_router, tags=['Auth'])
    app.include_router(chat_router, tags=['Chat'])
    @app.get(
        '/health',
        status_code=status.HTTP_200_OK,
        tags=['Infrastructure'],
        summary='Проверка статуса сервиса',
    )
    async def health_check():
        '''
        Возвращает статус работы приложения и текущее окружение.
        Не содержит бизнес-логики.
        '''
        return {
            'status': 'ok',
            'environment': settings.env,
            'service': settings.app_name,
        }

    return app

app = create_app()
