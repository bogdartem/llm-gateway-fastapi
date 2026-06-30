from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from app.usecases.chat import ChatUsecase
from app.api.deps import get_current_user_id, get_chat_usecase
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix='/chat', tags=['Chat'])


@router.post('', response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    user_id: int = Depends(get_current_user_id),
    usecase: ChatUsecase = Depends(get_chat_usecase)
):
    '''
    Отправляет сообщение в чат и получает ответ.
    Логика обработки и вызова LLM находится в usecase.
    '''
    try:
        assistant_message = await usecase.ask(
            user_id=user_id,
            user_prompt=request.prompt,
            system_prompt=request.system,
            temperature=request.temperature,
            max_history=request.max_history
        )

        return ChatResponse(
            answer=assistant_message
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f'Internal Server Error: {str(e)}')


@router.get('/history', response_model=List[ChatResponse])
async def get_history(
    user_id: int = Depends(get_current_user_id),
    usecase: ChatUsecase = Depends(get_chat_usecase)
):
    '''
    Получает историю переписки текущего пользователя.
    '''
    try:
        messages = await usecase._message_repository.get_last_messages(
            user_id=user_id, limit=100)
        dto_messages = [
            ChatResponse(answer=msg.get('content'))
            for msg in messages
        ]
        return dto_messages
    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f'Failed to retrieve history: {str(e)}')


@router.delete('/history', status_code=status.HTTP_204_NO_CONTENT)
async def clear_history(
    user_id: int = Depends(get_current_user_id),
    usecase: ChatUsecase = Depends(get_chat_usecase)
):
    '''
    Очищает историю переписки текущего пользователя.
    Возвращает No Content при успехе.
    '''
    try:
        await usecase._message_repository.delete_user_history(user_id=user_id)
        return None
    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f'Failed to clear history: {str(e)}')
