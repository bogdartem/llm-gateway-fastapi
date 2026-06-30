from typing import List, Dict
import httpx
from app.core.config import settings
from app.core.errors import OpenRouterAPIError


class OpenRouterClient:
    """
    Асинхронный клиент для взаимодействия с OpenRouter API.
    """

    def __init__(self, timeout: int = 30):
        self.api_key = settings.openrouter.api_key.get_secret_value()
        self.model = settings.openrouter.model
        self.base_url = settings.openrouter.base_url
        self.endpoint = settings.openrouter.endpoint
        self.site_url = settings.openrouter.site_url
        self.app_name = settings.openrouter.app_name
        self.timeout = timeout

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": self.site_url,
            "X-Title": self.app_name,
            "Content-Type": "application/json",
        }

    async def ask_llm(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
    ) -> str:
        url = f"{self.base_url}{self.endpoint}"
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    url,
                    json=payload,
                    headers=self._get_headers(),
                )
                response.raise_for_status()
            except httpx.TimeoutException:
                raise OpenRouterAPIError(status_code=0, message="Request timed out")
            except httpx.HTTPStatusError as e:
                error_message = "Unknown error"
                try:
                    error_data = e.response.json()
                    if "error" in error_data and "message" in error_data["error"]:
                        error_message = error_data["error"]["message"]
                    else:
                        error_message = e.response.text or str(e)
                except Exception:
                    error_message = e.response.text or str(e)
                raise OpenRouterAPIError(
                    status_code=e.response.status_code,
                    message=error_message,
                )
            except httpx.RequestError as e:
                raise OpenRouterAPIError(status_code=0, message=f"Network error: {str(e)}")

        data = response.json()
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            raise OpenRouterAPIError(status_code=0, message=f"Unexpected response format: {data}")
        return content
