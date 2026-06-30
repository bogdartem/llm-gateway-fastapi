from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    '''
    Схема запроса к LLM
    '''
    prompt: str = Field(
        ...,
        description='Основной текст запроса пользователя(обязательное поле).'
    )
    system: Optional[str] = Field(
        None,
        description=(
            'Cистемная инструкция, задающая роль или контекст для модели.')
    )
    max_history: int = Field(
        default=5,
        ge=0,
        description=(
            'Количество последних сообщений из истории диалога,'
            ' которые нужно учесть. 0 означает только текущий запрос.'
        )
    )
    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description=(
            'Параметр "креативности" модели. 0.0 - детерминированный ответ,'
            ' 1.0 - максимальная вариативность.'
        )
    )

    class Config:
        json_schema_extra = {
            'example': {
                'prompt': 'Объясни, почему небо голубое',
                'system': 'Ты учитель физики',
                'max_history': 3,
                'temperature': 0.5
            }
        }


class ChatResponse(BaseModel):
    '''
    Схема ответа LLM
    '''
    answer: str = Field(
        ...,
        description='Текстовый ответ модели на запрос пользователя.'
    )
