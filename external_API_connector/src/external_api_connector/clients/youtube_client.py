# src/external_api_connector/clients/youtube_client.py

"""
YouTube Data API v3 Client з уніфікацією форматів даних.
Документація: https://developers.google.com/youtube/v3
"""

import os
from typing import List, Dict, Optional
from dotenv import load_dotenv

from .base_client import BaseAPIClient, APIClientError

load_dotenv()


class YouTubeClient(BaseAPIClient):
    """
    Клієнт для роботи з YouTube Data API v3.
    Трансформує відповіді API у уніфікований формат для сумісності з іншими платформами.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: YouTube API ключ (якщо не вказаний, береться з .env)
        """
        api_key = api_key or os.getenv("YOUTUBE_API_KEY")
        super().__init__(
            api_key=api_key,
            base_url="https://www.googleapis.com/youtube/v3",
            timeout=10.0
        )
    
    def get_client_name(self) -> str:
        return "YouTube"
    
    # ============================================================
    # HELPER FUNCTIONS: Типова безпека
    # ============================================================
    
    @staticmethod
    def _safe_int(value, default: int = 0) -> int:
        """
        Безпечне приведення до int з fallback на default.
        
        Обробляє:
            - None → default
            - str "123" → 123
            - str "abc" → default
            - float 123.45 → 123
            - bool True → 1
        """
        if value is None:
            return default
        
        try:
            if isinstance(value, int):
                return value
            
            if isinstance(value, float):
                return int(value)
            
            if isinstance(value, str):
                cleaned = value.strip().replace(",", "")
                return int(cleaned) if cleaned else default
            
            return int(value)
            
        except (ValueError, TypeError, OverflowError):
            return default
    
    @staticmethod
    def _safe_str(value, default: str = "") -> str:
        """
        Безпечне приведення до str з fallback на default.
        
        Обробляє:
            - None → default
            - int/float → їх string representation
            - bool → "True"/"False"
        """
        if value is None:
            return default
        
        try:
            return str(value).strip()
        except Exception:
            return default
    
    @staticmethod
    def _safe_dict(value) -> dict:
        """Повертає dict або {} якщо value не dict."""
        return value if isinstance(value, dict) else {}
    
    @staticmethod
    def _safe_list(value) -> list:
        """Повертає list або [] якщо value не list."""
        return value if isinstance(value, list) else []
    
    # ============================================================
    # PUBLIC API: Основні методи
    # ============================================================
    
    async def fetch_comments(
        self,
        video_id: str,
        max_results: int = 10,
        order: str = "time"
    ) -> List[Dict]:
        """
        Отримати коментарі з YouTube відео у УНІФІКОВАНОМУ форматі.
        
        Args:
            video_id: YouTube Video ID
            max_results: Максимальна кількість коментарів (1-100)
            order: Порядок сортування ('time' | 'relevance')
            
        Returns:
            List[Dict]: Список коментарів у уніфікованому форматі:
                {
                    "id": str,
                    "text": str,
                    "author": str,
                    "author_id": str,
                    "created_time": str,
                    "updated_time": str,
                    "like_count": int,
                    "comment_count": int,  # totalReplyCount
                    ...
                }
            
        Raises:
            APIClientError: При помилках YouTube API
        """
        url = f"{self.base_url}/commentThreads"
        
        params = {
            "part": "snippet,replies",
            "videoId": video_id,
            "key": self.api_key,
            "maxResults": min(max_results, 100),
            "textFormat": "plainText",
            "order": order
        }
        
        try:
            data = await self._make_request("GET", url, params=params)
            
            # Трансформуємо у уніфікований формат
            comments = self._transform_comments(data)
            return comments
            
        except APIClientError as e:
            raise APIClientError(
                message=f"Failed to fetch comments for video '{video_id}': {e.message}",
                status_code=e.status_code,
                response=e.response
            )
    
    async def fetch_comment_by_id(self, comment_id: str) -> Optional[Dict]:
        """
        Отримати конкретний коментар за ID у УНІФІКОВАНОМУ форматі.
        
        Args:
            comment_id: YouTube Comment ID
            
        Returns:
            Optional[Dict]: Уніфікований коментар або None якщо не знайдено
        """
        url = f"{self.base_url}/comments"
        
        params = {
            "part": "snippet",
            "id": comment_id,
            "key": self.api_key,
            "textFormat": "plainText"
        }
        
        try:
            data = await self._make_request("GET", url, params=params)
            
            items = data.get("items", [])
            if not items:
                return None
            
            # Трансформуємо single comment у уніфікований формат
            return self._transform_single_comment(items[0])
            
        except APIClientError as e:
            if e.status_code == 404:
                return None
            raise
    
    # ============================================================
    # TRANSFORMATION: Уніфікація форматів даних
    # ============================================================
    
    def _transform_comments(self, raw_data: Dict) -> List[Dict]:
        """
        Трансформує відповідь YouTube API у уніфікований формат.
        
        YouTube API Response Structure:
        {
            "items": [
                {
                    "kind": "youtube#commentThread",
                    "etag": "...",
                    "id": "Ugy0DsNO2Aqzt0spoO94AaABAg",
                    "snippet": {
                        "topLevelComment": {
                            "snippet": {
                                "authorDisplayName": "@Username",
                                "textDisplay": "Comment text",
                                "textOriginal": "Comment text",
                                "likeCount": 0,
                                "publishedAt": "2026-02-01T10:21:07Z",
                                "updatedAt": "2026-02-01T10:21:07Z",
                                ...
                            }
                        },
                        "totalReplyCount": 0,
                        "canReply": true,
                        "isPublic": true
                    },
                    "replies": {
                        "comments": [...]
                    }
                }
            ]
        }
        
        Returns:
            List[Dict]: Уніфіковані коментарі з гарантованими типами полів
        """
        items = self._safe_list(raw_data.get("items"))
        
        transformed_comments = []
        
        for item in items:
            # Витягуємо snippet
            snippet = self._safe_dict(item.get("snippet"))
            top_level_comment = self._safe_dict(snippet.get("topLevelComment"))
            comment_snippet = self._safe_dict(top_level_comment.get("snippet"))
            
            # ============================================================
            # EXTRACTION: Базова інформація
            # ============================================================
            comment_id = self._safe_str(
                item.get("id"),
                default=""
            )
            
            # YouTube використовує textOriginal (plain text) та textDisplay (HTML)
            text_original = self._safe_str(comment_snippet.get("textOriginal"))
            text_display = self._safe_str(comment_snippet.get("textDisplay"))
            
            # Пріоритет: textOriginal > textDisplay
            text = text_original if text_original else text_display
            
            # ============================================================
            # EXTRACTION: Автор
            # ============================================================
            author_name = self._safe_str(
                comment_snippet.get("authorDisplayName"),
                default="Unknown"
            )
            
            # authorChannelId може бути dict {"value": "..."} або string
            author_channel_id_raw = comment_snippet.get("authorChannelId")
            if isinstance(author_channel_id_raw, dict):
                author_id = self._safe_str(author_channel_id_raw.get("value"))
            else:
                author_id = self._safe_str(author_channel_id_raw)
            
            # ============================================================
            # EXTRACTION: Час публікації
            # ============================================================
            created_time = self._safe_str(
                comment_snippet.get("publishedAt"),
                default=""
            )
            
            updated_time = self._safe_str(
                comment_snippet.get("updatedAt"),
                default=""
            )
            
            # ============================================================
            # EXTRACTION: Статистика
            # ============================================================
            like_count = self._safe_int(
                comment_snippet.get("likeCount"),
                default=0
            )
            
            # Кількість відповідей (для top-level коментарів)
            reply_count = self._safe_int(
                snippet.get("totalReplyCount"),
                default=0
            )
            
            # ============================================================
            # EXTRACTION: Додаткова інформація
            # ============================================================
            video_id = self._safe_str(comment_snippet.get("videoId"))
            channel_id = self._safe_str(comment_snippet.get("channelId"))
            parent_id = self._safe_str(comment_snippet.get("parentId"))
            
            author_profile_image = self._safe_str(
                comment_snippet.get("authorProfileImageUrl")
            )
            author_channel_url = self._safe_str(
                comment_snippet.get("authorChannelUrl")
            )
            
            # Thread metadata
            can_reply = snippet.get("canReply", False)
            is_public = snippet.get("isPublic", True)
            viewer_rating = self._safe_str(comment_snippet.get("viewerRating"))
            
            # ============================================================
            # EXTRACTION: Replies (відповіді на коментар)
            # ============================================================
            replies_data = self._safe_dict(item.get("replies"))
            replies = self._transform_replies(replies_data)
            
            # ============================================================
            # ASSEMBLY: Уніфікований формат
            # ============================================================
            transformed_comments.append({
                # === УНІФІКОВАНІ ПОЛЯ (сумісні з Facebook/Twitter) ===
                
                # Базова інформація (str)
                "id": comment_id,
                "text": text,  # ← КРИТИЧНО: Уніфіковане поле
                
                # Автор (str)
                "author": author_name,
                "author_id": author_id,
                
                # Час (str, ISO 8601)
                "created_time": created_time,
                "updated_time": updated_time,
                
                # Статистика (int, гарантовано >= 0)
                "like_count": like_count,
                "comment_count": reply_count,  # Для сумісності з іншими API
                
                # Метадані
                "video_id": video_id,
                "channel_id": channel_id,
                "parent_id": parent_id if parent_id else None,
                
                # === YOUTUBE-СПЕЦИФІЧНІ ПОЛЯ ===
                
                # Додаткова інформація про автора
                "author_profile_image_url": author_profile_image,
                "author_channel_url": author_channel_url,
                
                # Thread metadata
                "can_reply": can_reply,
                "is_public": is_public,
                "viewer_rating": viewer_rating,
                
                # Відповіді (якщо є)
                "replies": replies,
                
                # YouTube Resource metadata (для debugging)
                "_youtube_kind": item.get("kind", ""),
                "_youtube_etag": item.get("etag", ""),
            })
        
        return transformed_comments
    
    def _transform_replies(self, replies_data: Dict) -> List[Dict]:
        """
        Трансформує відповіді на коментар у уніфікований формат.
        
        Args:
            replies_data: Dict з ключем "comments" що містить масив replies
            
        Returns:
            List[Dict]: Уніфіковані відповіді
        """
        comments = self._safe_list(replies_data.get("comments"))
        
        transformed_replies = []
        
        for reply_item in comments:
            reply_snippet = self._safe_dict(reply_item.get("snippet"))
            
            # ============================================================
            # EXTRACTION: Базова інформація
            # ============================================================
            reply_id = self._safe_str(reply_item.get("id"))
            
            text_original = self._safe_str(reply_snippet.get("textOriginal"))
            text_display = self._safe_str(reply_snippet.get("textDisplay"))
            text = text_original if text_original else text_display
            
            # ============================================================
            # EXTRACTION: Автор
            # ============================================================
            author_name = self._safe_str(
                reply_snippet.get("authorDisplayName"),
                default="Unknown"
            )
            
            author_channel_id_raw = reply_snippet.get("authorChannelId")
            if isinstance(author_channel_id_raw, dict):
                author_id = self._safe_str(author_channel_id_raw.get("value"))
            else:
                author_id = self._safe_str(author_channel_id_raw)
            
            # ============================================================
            # EXTRACTION: Час та статистика
            # ============================================================
            created_time = self._safe_str(reply_snippet.get("publishedAt"))
            updated_time = self._safe_str(reply_snippet.get("updatedAt"))
            like_count = self._safe_int(reply_snippet.get("likeCount"))
            
            # ============================================================
            # EXTRACTION: Додаткова інформація
            # ============================================================
            video_id = self._safe_str(reply_snippet.get("videoId"))
            channel_id = self._safe_str(reply_snippet.get("channelId"))
            parent_id = self._safe_str(reply_snippet.get("parentId"))
            
            author_profile_image = self._safe_str(
                reply_snippet.get("authorProfileImageUrl")
            )
            author_channel_url = self._safe_str(
                reply_snippet.get("authorChannelUrl")
            )
            
            viewer_rating = self._safe_str(reply_snippet.get("viewerRating"))
            
            # ============================================================
            # ASSEMBLY: Уніфікований формат
            # ============================================================
            transformed_replies.append({
                # === УНІФІКОВАНІ ПОЛЯ ===
                "id": reply_id,
                "text": text,
                "author": author_name,
                "author_id": author_id,
                "created_time": created_time,
                "updated_time": updated_time,
                "like_count": like_count,
                "comment_count": 0,  # Replies не мають sub-replies
                
                # Метадані
                "video_id": video_id,
                "channel_id": channel_id,
                "parent_id": parent_id,
                
                # === YOUTUBE-СПЕЦИФІЧНІ ПОЛЯ ===
                "author_profile_image_url": author_profile_image,
                "author_channel_url": author_channel_url,
                "viewer_rating": viewer_rating,
                
                # Replies не мають canReply, isPublic, totalReplyCount
                "can_reply": None,
                "is_public": None,
                "replies": [],  # Replies не мають nested replies
                
                # YouTube Resource metadata
                "_youtube_kind": reply_item.get("kind", ""),
                "_youtube_etag": reply_item.get("etag", ""),
            })
        
        return transformed_replies
    
    def _transform_single_comment(self, item: Dict) -> Dict:
        """
        Трансформує окремий коментар (з fetch_comment_by_id) у уніфікований формат.
        
        Args:
            item: Dict з YouTube API response для single comment
            
        Returns:
            Dict: Уніфікований коментар
        """
        snippet = self._safe_dict(item.get("snippet"))
        
        # ============================================================
        # EXTRACTION: Базова інформація
        # ============================================================
        comment_id = self._safe_str(item.get("id"))
        
        text_original = self._safe_str(snippet.get("textOriginal"))
        text_display = self._safe_str(snippet.get("textDisplay"))
        text = text_original if text_original else text_display
        
        # ============================================================
        # EXTRACTION: Автор
        # ============================================================
        author_name = self._safe_str(
            snippet.get("authorDisplayName"),
            default="Unknown"
        )
        
        author_channel_id_raw = snippet.get("authorChannelId")
        if isinstance(author_channel_id_raw, dict):
            author_id = self._safe_str(author_channel_id_raw.get("value"))
        else:
            author_id = self._safe_str(author_channel_id_raw)
        
        # ============================================================
        # EXTRACTION: Час та статистика
        # ============================================================
        created_time = self._safe_str(snippet.get("publishedAt"))
        updated_time = self._safe_str(snippet.get("updatedAt"))
        like_count = self._safe_int(snippet.get("likeCount"))
        
        # ============================================================
        # EXTRACTION: Додаткова інформація
        # ============================================================
        video_id = self._safe_str(snippet.get("videoId"))
        channel_id = self._safe_str(snippet.get("channelId"))
        parent_id = self._safe_str(snippet.get("parentId"))
        
        author_profile_image = self._safe_str(snippet.get("authorProfileImageUrl"))
        author_channel_url = self._safe_str(snippet.get("authorChannelUrl"))
        viewer_rating = self._safe_str(snippet.get("viewerRating"))
        
        # ============================================================
        # ASSEMBLY: Уніфікований формат
        # ============================================================
        return {
            # === УНІФІКОВАНІ ПОЛЯ ===
            "id": comment_id,
            "text": text,
            "author": author_name,
            "author_id": author_id,
            "created_time": created_time,
            "updated_time": updated_time,
            "like_count": like_count,
            "comment_count": 0,  # Single comment не має reply count
            
            # Метадані
            "video_id": video_id,
            "channel_id": channel_id,
            "parent_id": parent_id if parent_id else None,
            
            # === YOUTUBE-СПЕЦИФІЧНІ ПОЛЯ ===
            "author_profile_image_url": author_profile_image,
            "author_channel_url": author_channel_url,
            "viewer_rating": viewer_rating,
            
            # Single comment не має thread metadata
            "can_reply": None,
            "is_public": None,
            "replies": [],
            
            # YouTube Resource metadata
            "_youtube_kind": item.get("kind", ""),
            "_youtube_etag": item.get("etag", ""),
        }
    
    # ============================================================
    # DEPRECATED: Старі методи для backward compatibility
    # ============================================================
    
    def _parse_comment(self, item: Dict) -> Dict:
        """
        ⚠️ DEPRECATED: Використовуйте _transform_comments() замість цього.
        
        Збережено для backward compatibility з існуючим кодом.
        """
        # Просто викликаємо новий метод і повертаємо перший елемент
        transformed = self._transform_comments({"items": [item]})
        return transformed[0] if transformed else {}
    
    def _parse_replies(self, replies_data: Dict) -> List[Dict]:
        """
        ⚠️ DEPRECATED: Використовуйте _transform_replies() замість цього.
        
        Збережено для backward compatibility з існуючим кодом.
        """
        return self._transform_replies(replies_data)
    
    def _parse_single_comment(self, item: Dict) -> Dict:
        """
        ⚠️ DEPRECATED: Використовуйте _transform_single_comment() замість цього.
        
        Збережено для backward compatibility з існуючим кодом.
        """
        return self._transform_single_comment(item)