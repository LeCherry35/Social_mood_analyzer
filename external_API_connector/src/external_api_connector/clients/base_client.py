# src/external_api_connector/clients/base_client.py

"""
Базовий клас для всіх API клієнтів.
Забезпечує уніфіковану обробку помилок та конфігурації.
"""

import httpx
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from datetime import datetime


class APIClientError(Exception):
    """Базова помилка для всіх API клієнтів."""
    
    def __init__(self, message: str, status_code: Optional[int] = None, response: Optional[Dict] = None):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)


class BaseAPIClient(ABC):
    """
    Абстрактний базовий клас для API клієнтів.
    
    Надає:
    - Уніфіковану обробку HTTP помилок
    - Конфігурацію timeout
    - Логування запитів
    """
    
    def __init__(
        self, 
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = 10.0
    ):
        """
        Args:
            api_key: API ключ для автентифікації
            base_url: Базовий URL для API
            timeout: Timeout для HTTP запитів у секундах
        """
        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout
        
        if not self.api_key:
            raise APIClientError(f"{self.__class__.__name__}: API key is required")
    
    @abstractmethod
    def get_client_name(self) -> str:
        """Повертає назву клієнта для логування."""
        pass
    
    async def _make_request(
        self,
        method: str,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        json_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Виконує HTTP запит з обробкою помилок.
        
        Args:
            method: HTTP метод (GET, POST, etc.)
            url: URL для запиту
            params: Query параметри
            headers: HTTP заголовки
            json_data: JSON body для POST/PUT
            
        Returns:
            Dict з відповіддю API
            
        Raises:
            APIClientError: При помилках API
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.request(
                    method=method,
                    url=url,
                    params=params,
                    headers=headers,
                    json=json_data
                )
                
                response.raise_for_status()
                return response.json()
                
            except httpx.HTTPStatusError as e:
                raise APIClientError(
                    message=f"{self.get_client_name()} API error: {e.response.text}",
                    status_code=e.response.status_code,
                    response=e.response.json() if e.response.content else None
                )
            except httpx.TimeoutException:
                raise APIClientError(
                    message=f"{self.get_client_name()} API timeout after {self.timeout}s"
                )
            except Exception as e:
                raise APIClientError(
                    message=f"{self.get_client_name()} unexpected error: {str(e)}"
                )
    
    def _get_timestamp(self) -> str:
        """Повертає поточний timestamp у ISO форматі."""
        return datetime.utcnow().isoformat() + "Z"