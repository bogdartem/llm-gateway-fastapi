from dataclasses import dataclass
from enum import Enum
from typing import List
from app.repositories.chat_messages import MessageRepository
from app.services.openrouter_client import OpenRouterClient


class MessageRole(str, Enum):
    SYSTEM = 'system'
    USER = 'user'
    ASSISTANT = 'assistant'


@dataclass
class Message:
    role: MessageRole
    content: str


class ChatUsecase:
    def __init__(
        self,
        message_repository: MessageRepository,
        openrouter_client: OpenRouterClient,
    ):
        self._message_repository = message_repository
        self._openrouter_client = openrouter_client

    async def ask(
        self,
        user_id: str,
        user_prompt: str,
        system_prompt: str,
        temperature: float,
        max_history: int
    ) -> str:
        messages_for_model: List[dict] = []

        # Добавляем системную инструкцию, если она передана
        if system_prompt:
            messages_for_model.append({
                'role': MessageRole.SYSTEM.value,
                'content': system_prompt
            })

        # Получаем историю
        history = await self._message_repository.get_last_messages(
            user_id=user_id, limit=max_history
        )
        for msg in history:
            messages_for_model.append({
                'role': msg.get('role'),
                'content': msg.get('content')
            })

        # Текущий запрос пользователя
        messages_for_model.append({
            'role': MessageRole.USER.value,
            'content': user_prompt
        })

        # Сохраняем запрос пользователя
        await self._message_repository.add_message(
            user_id=user_id,
            role=MessageRole.USER,
            content=user_prompt
        )

        try:
            # Вызываем OpenRouter (асинхронно, передаём только сообщения и температуру)
            response_text = await self._openrouter_client.ask_llm(
                messages_for_model,
                temperature
            )
        except Exception as e:
            raise RuntimeError(f'Ошибка при обращении к LLM: {e}')

        # Сохраняем ответ
        await self._message_repository.add_message(
            user_id=user_id,
            role=MessageRole.ASSISTANT,
            content=response_text
        )

        return response_text
