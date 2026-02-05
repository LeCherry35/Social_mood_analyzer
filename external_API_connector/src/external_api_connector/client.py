"""YouTube API Client для отримання коментарів"""
import os
import httpx
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("YOUTUBE_API_KEY")
VIDEO_ID = os.getenv("YOUTUBE_VIDEO_ID")
BASE_URL = "https://www.googleapis.com/youtube/v3/commentThreads"


async def fetch_youtube_comments(
    video_id: str = VIDEO_ID,
    max_results: int = 10,
    order: str = "time"  # time | relevance
) -> List[Dict]:
    """
    Отримати коментарі з YouTube відео з повною інформацією.
    
    Args:
        video_id: YouTube Video ID
        max_results: Максимальна кількість коментарів (1-100)
        order: Порядок сортування ('time' | 'relevance')
        
    Returns:
        List[Dict]: Список коментарів з повними даними
        
    Raises:
        httpx.HTTPStatusError: Помилка YouTube API
    """
    params = {
        "part": "snippet,replies",  # ← Додано "replies" для отримання відповідей
        "videoId": video_id,
        "key": API_KEY,
        "maxResults": max_results,
        "textFormat": "plainText",  # plainText | html
        "order": order
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(BASE_URL, params=params)
        response.raise_for_status()
        data = response.json()
        
        comments = []
        for item in data.get("items", []):
            # Парсинг top-level коментаря
            comment = parse_comment(item)
            comments.append(comment)
            
            # Парсинг відповідей (replies), якщо вони є
            if "replies" in item:
                replies = parse_replies(item["replies"])
                comment["replies"] = replies
            else:
                comment["replies"] = []
        
        return comments


def parse_comment(item: Dict) -> Dict:
    """
    Парсинг top-level коментаря з повними метаданими.
    
    Args:
        item: Об'єкт commentThread з YouTube API
        
    Returns:
        Dict: Структурований коментар з усіма полями
    """
    # Top-level resource fields
    kind = item.get("kind")
    etag = item.get("etag")
    comment_id = item.get("id")
    
    # Snippet (основна інформація про коментар)
    snippet = item["snippet"]["topLevelComment"]["snippet"]
    
    # Snippet thread-level fields
    thread_snippet = item["snippet"]
    
    return {
        # === Top-Level Resource Fields ===
        "kind": kind,
        "etag": etag,
        "id": comment_id,
        
        # === Basic Information ===
        "authorDisplayName": snippet.get("authorDisplayName"),
        "authorProfileImageUrl": snippet.get("authorProfileImageUrl"),
        "authorChannelUrl": snippet.get("authorChannelUrl"),
        "authorChannelId": snippet.get("authorChannelId", {}).get("value"),
        "channelId": snippet.get("channelId"),
        "videoId": snippet.get("videoId"),
        
        # === Comment Content ===
        "textDisplay": snippet.get("textDisplay"),
        "textOriginal": snippet.get("textOriginal"),
        
        # === Engagement & Status ===
        "likeCount": snippet.get("likeCount", 0),
        "viewerRating": snippet.get("viewerRating"),  # like | none | dislike
        "moderationStatus": snippet.get("moderationStatus"),  # published | heldForReview | likelySpam | rejected
        
        # === Timestamps ===
        "publishedAt": snippet.get("publishedAt"),
        "updatedAt": snippet.get("updatedAt"),
        
        # === Thread Information (for top-level comments) ===
        "canReply": thread_snippet.get("canReply", False),
        "totalReplyCount": thread_snippet.get("totalReplyCount", 0),
        "isPublic": thread_snippet.get("isPublic", True),
        
        # === Reply Information ===
        "parentId": snippet.get("parentId"),  # None для top-level коментарів
        
        # Replies будуть додані окремо в fetch_youtube_comments
    }


def parse_replies(replies_data: Dict) -> List[Dict]:
    """
    Парсинг відповідей на коментар.
    
    Args:
        replies_data: Об'єкт replies з YouTube API
        
    Returns:
        List[Dict]: Список відповідей
    """
    replies = []
    
    for reply_item in replies_data.get("comments", []):
        reply_snippet = reply_item["snippet"]
        
        reply = {
            # === Top-Level Resource Fields ===
            "kind": reply_item.get("kind"),
            "etag": reply_item.get("etag"),
            "id": reply_item.get("id"),
            
            # === Basic Information ===
            "authorDisplayName": reply_snippet.get("authorDisplayName"),
            "authorProfileImageUrl": reply_snippet.get("authorProfileImageUrl"),
            "authorChannelUrl": reply_snippet.get("authorChannelUrl"),
            "authorChannelId": reply_snippet.get("authorChannelId", {}).get("value"),
            "channelId": reply_snippet.get("channelId"),
            "videoId": reply_snippet.get("videoId"),
            
            # === Comment Content ===
            "textDisplay": reply_snippet.get("textDisplay"),
            "textOriginal": reply_snippet.get("textOriginal"),
            
            # === Engagement & Status ===
            "likeCount": reply_snippet.get("likeCount", 0),
            "viewerRating": reply_snippet.get("viewerRating"),
            "moderationStatus": reply_snippet.get("moderationStatus"),
            
            # === Timestamps ===
            "publishedAt": reply_snippet.get("publishedAt"),
            "updatedAt": reply_snippet.get("updatedAt"),
            
            # === Reply Information ===
            "parentId": reply_snippet.get("parentId"),  # ID батьківського коментаря
            
            # Thread information не застосовується до replies
            "canReply": None,
            "totalReplyCount": None,
            "isPublic": None,
        }
        
        replies.append(reply)
    
    return replies


async def fetch_comment_by_id(comment_id: str) -> Optional[Dict]:
    """
    Отримати конкретний коментар за ID.
    
    Args:
        comment_id: ID коментаря
        
    Returns:
        Optional[Dict]: Коментар або None
    """
    url = "https://www.googleapis.com/youtube/v3/comments"
    
    params = {
        "part": "snippet",
        "id": comment_id,
        "key": API_KEY,
        "textFormat": "plainText"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        items = data.get("items", [])
        if not items:
            return None
        
        # Використовуємо спрощену версію парсингу
        reply_snippet = items[0]["snippet"]
        
        return {
            "kind": items[0].get("kind"),
            "etag": items[0].get("etag"),
            "id": items[0].get("id"),
            "authorDisplayName": reply_snippet.get("authorDisplayName"),
            "authorProfileImageUrl": reply_snippet.get("authorProfileImageUrl"),
            "authorChannelUrl": reply_snippet.get("authorChannelUrl"),
            "authorChannelId": reply_snippet.get("authorChannelId", {}).get("value"),
            "channelId": reply_snippet.get("channelId"),
            "videoId": reply_snippet.get("videoId"),
            "textDisplay": reply_snippet.get("textDisplay"),
            "textOriginal": reply_snippet.get("textOriginal"),
            "likeCount": reply_snippet.get("likeCount", 0),
            "viewerRating": reply_snippet.get("viewerRating"),
            "moderationStatus": reply_snippet.get("moderationStatus"),
            "publishedAt": reply_snippet.get("publishedAt"),
            "updatedAt": reply_snippet.get("updatedAt"),
            "parentId": reply_snippet.get("parentId"),
        }