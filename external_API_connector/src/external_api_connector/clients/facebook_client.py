# src/external_api_connector/clients/facebook_client.py

"""
Facebook Scraper Client через RapidAPI.
Використовує: https://rapidapi.com/social-api1-instagram/api/facebook-scraper3
"""

import os
from typing import List, Dict, Optional
from datetime import datetime
from dotenv import load_dotenv

from .base_client import BaseAPIClient, APIClientError

load_dotenv()


class FacebookClient(BaseAPIClient):
    """
    Клієнт для роботи з Facebook через RapidAPI.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: RapidAPI ключ (якщо не вказаний, береться з .env)
        """
        api_key = api_key or os.getenv("RAPIDAPI_KEY")
        super().__init__(
            api_key=api_key,
            base_url="https://facebook-scraper3.p.rapidapi.com",
            timeout=15.0
        )
        
        self.rapidapi_host = "facebook-scraper3.p.rapidapi.com"
    
    def get_client_name(self) -> str:
        return "Facebook (RapidAPI)"
    
    def _get_headers(self) -> Dict[str, str]:
        """Повертає заголовки для RapidAPI."""
        return {
            "x-rapidapi-key": self.api_key,
            "x-rapidapi-host": self.rapidapi_host
        }
    
    async def search_posts(
        self,
        query: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        max_results: int = 10
    ) -> List[Dict]:
        """
        Пошук постів на Facebook.
        
        Args:
            query: Пошуковий запит
            start_date: НЕ ПІДТРИМУЄТЬСЯ цим API
            end_date: НЕ ПІДТРИМУЄТЬСЯ цим API
            max_results: Максимальна кількість результатів
            
        Returns:
            List[Dict]: Список постів з метаданими
            
        Example:
            >>> client = FacebookClient()
            >>> posts = await client.search_posts("facebook", max_results=10)
        """
        url = f"{self.base_url}/search/posts"
        
        params = {
            "query": query
        }
        
        try:
            data = await self._make_request(
                method="GET",
                url=url,
                params=params,
                headers=self._get_headers()
            )
            
            posts = self._transform_posts(data)
            return posts[:max_results]
            
        except APIClientError as e:
            raise APIClientError(
                message=f"Facebook search failed for query '{query}': {e.message}",
                status_code=e.status_code,
                response=e.response
            )
    
    async def get_post_comments(
        self,
        post_id: str,
        max_results: int = 50
    ) -> List[Dict]:
        """
        Отримати коментарі до Facebook поста.
        
        Args:
            post_id: Facebook Post ID (format: pfbid...)
            max_results: Максимальна кількість коментарів
            
        Returns:
            List[Dict]: Список коментарів
            
        Example:
            >>> client = FacebookClient()
            >>> comments = await client.get_post_comments(
            ...     "pfbid02BzYRNmoznsZjci5FuztPUb9mKd9ameNVYSBweaBEvb8oEzSMjcs8nbXnMkYA5Benl",
            ...     max_results=50
            ... )
        """
        url = f"{self.base_url}/post/comments"
        
        params = {
            "post_id": post_id
        }
        
        try:
            data = await self._make_request(
                method="GET",
                url=url,
                params=params,
                headers=self._get_headers()
            )
            
            comments = self._transform_comments(data)
            return comments[:max_results]
            
        except APIClientError as e:
            raise APIClientError(
                message=f"Failed to fetch comments for post '{post_id}': {e.message}",
                status_code=e.status_code,
                response=e.response
            )
    
    def _transform_posts(self, raw_data: Dict) -> List[Dict]:
        """
        Трансформує відповідь RapidAPI у уніфікований формат.
        
        API Response Structure:
        {
            "results": [
                {
                    "post_id": "1411249153425619e",
                    "type": "post",
                    "url": "https://www.facebook.com/...",
                    "message": "Text content",
                    "message_rich": "Rich text content",
                    "timestamp": 1770224400,
                    "comments_count": 13237,
                    "reactions_count": 26293,
                    "reshare_count": 702,
                    "reactions": {...},
                    "author": {
                        "id": "100064860875397",
                        "name": "Facebook"
                    }
                }
            ]
        }
        """
        posts = raw_data.get("results", [])
        
        transformed_posts = []
        
        for post in posts:
            transformed_posts.append({
                # Базова інформація
                "id": post.get("post_id", ""),
                "text": post.get("message", ""),
                "text_rich": post.get("message_rich", ""),
                
                # Автор
                "author": post.get("author", {}).get("name", "Unknown"),
                "author_id": post.get("author", {}).get("id", ""),
                
                # Час публікації
                "created_time": self._convert_timestamp(post.get("timestamp")),
                
                # Статистика
                "likes_count": post.get("reactions_count", 0),
                "comments_count": post.get("comments_count", 0),
                "shares_count": post.get("reshare_count", 0),
                
                # Детальні реакції
                "reactions": post.get("reactions", {}),
                
                # Додаткова інформація
                "url": post.get("url", ""),
                "type": post.get("type", "post")
            })
        
        return transformed_posts
    
    def _transform_comments(self, raw_data: Dict) -> List[Dict]:
        """
        Трансформує коментарі у уніфікований формат.
        
        API Response може мати різну структуру:
        
        Варіант 1 (dict з ключем "comments"):
        {
            "comments": [
                {
                    "comment_id": "...",
                    "text": "...",
                    "author": {...},
                    "timestamp": 1234567890,
                    ...
                }
            ]
        }
        
        Варіант 2 (прямий список):
        [
            {
                "comment_id": "...",
                "text": "...",
                ...
            }
        ]
        """
        # Визначаємо структуру відповіді
        if isinstance(raw_data, dict):
            # Спробуємо різні можливі ключі
            comments = (
                raw_data.get("comments") or 
                raw_data.get("results") or 
                raw_data.get("data") or
                []
            )
        elif isinstance(raw_data, list):
            # Відповідь вже є списком
            comments = raw_data
        else:
            comments = []
        
        transformed_comments = []
        
        for comment in comments:
            # Витягуємо дані з різних можливих структур
            comment_id = (
                comment.get("comment_id") or 
                comment.get("id") or 
                ""
            )
            
            text = (
                comment.get("text") or 
                comment.get("message") or 
                comment.get("comment_text") or
                ""
            )
            
            # Обробка автора
            author_data = comment.get("author", {})
            if isinstance(author_data, dict):
                author_name = author_data.get("name", "Unknown")
                author_id = author_data.get("id", "")
            elif isinstance(author_data, str):
                author_name = author_data
                author_id = ""
            else:
                author_name = comment.get("author_name", "Unknown")
                author_id = comment.get("author_id", "")
            
            # Обробка timestamp
            timestamp = (
                comment.get("timestamp") or
                comment.get("created_time") or
                comment.get("time")
            )
            
            # Обробка лайків
            like_count = (
                comment.get("reactions_count") or
                comment.get("like_count") or
                comment.get("likes") or
                0
            )
            
        # Обробка лайків з ГАРАНТОВАНИМ приведенням до int
        like_count_raw = (
            comment.get("reactions_count") or
            comment.get("like_count") or
            comment.get("likes") or
            0
        )
        
        # ✅ КРИТИЧНО: Явне приведення до int
        try:
            like_count = int(like_count_raw)
        except (ValueError, TypeError):
            like_count = 0
        
        # Аналогічно для comment_count
        reply_count_raw = comment.get("reply_count", 0)
        try:
            comment_count = int(reply_count_raw)
        except (ValueError, TypeError):
            comment_count = 0
        
        transformed_comments.append({
            "id": comment_id,
            "text": text,
            "author": author_name,
            "author_id": author_id,
            "created_time": self._convert_timestamp(timestamp),
            
            # ✅ Гарантовано числові значення
            "like_count": like_count,
            "comment_count": comment_count,
            
            "parent_id": comment.get("parent_id"),
        })
    
        return transformed_comments
    
    def _convert_timestamp(self, timestamp: Optional[int]) -> str:
        """
        Конвертує Unix timestamp у ISO 8601 формат.
        
        Args:
            timestamp: Unix timestamp (секунди)
        
        Returns:
            ISO 8601 formatted string (наприклад: "2026-02-05T10:30:00Z")
        """
        if not timestamp:
            return ""
        
        try:
            dt = datetime.fromtimestamp(timestamp)
            return dt.isoformat() + "Z"
        except Exception:
            return ""