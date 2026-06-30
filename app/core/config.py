from pathlib import Path
from pydantic import BaseModel, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class JWTSettings(BaseModel):
    '''
    Настройки JWT
    '''
    secret: SecretStr
    alg: str = 'HS256'
    access_token_expire_minutes: int


class OpenRouterSettings(BaseModel):
    '''
    Настройки OpenRouter API
    '''
    api_key: SecretStr
    base_url: str
    endpoint: str
    model: str
    app_name: str
    site_url: str = "https://example.com"


class Settings(BaseSettings):
    '''
    Читает переменные окружения из файла .env
    '''
    app_name: str
    env: str
    sqlite_path: Path
    jwt: JWTSettings
    openrouter: OpenRouterSettings

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        env_nested_delimiter='__',
        extra='ignore'
    )


settings = Settings()
