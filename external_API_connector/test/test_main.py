import pytest
from fastapi.testclient import TestClient
from external_api_connector.main import app

client = TestClient(app)


def test_youtube_comments_success():
    """Тест успішного отримання коментарів з усіма полями"""
    response = client.get("/youtube/comments?video_id=dQw4w9WgXcQ&max_results=2")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    
    if len(data) > 0:
        comment = data[0]
        
        # Перевірка Top-Level Resource Fields
        assert "kind" in comment
        assert "etag" in comment
        assert "id" in comment
        
        # Перевірка Basic Information
        assert "authorDisplayName" in comment
        assert "authorProfileImageUrl" in comment
        assert "authorChannelUrl" in comment
        assert "authorChannelId" in comment
        assert "channelId" in comment
        assert "videoId" in comment
        
        # Перевірка Comment Content
        assert "textDisplay" in comment
        assert "textOriginal" in comment
        
        # Перевірка Engagement & Status
        assert "likeCount" in comment
        assert isinstance(comment["likeCount"], int)
        assert "viewerRating" in comment
        assert "moderationStatus" in comment
        
        # Перевірка Timestamps
        assert "publishedAt" in comment
        assert "updatedAt" in comment
        
        # Перевірка Thread Information
        assert "canReply" in comment
        assert "totalReplyCount" in comment
        assert "isPublic" in comment
        
        # Перевірка наявності replies
        assert "replies" in comment
        assert isinstance(comment["replies"], list)


def test_youtube_comments_with_order():
    """Тест з параметром сортування"""
    response = client.get("/youtube/comments?video_id=dQw4w9WgXcQ&max_results=5&order=relevance")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_youtube_comments_invalid_order():
    """Тест з некоректним параметром order"""
    response = client.get("/youtube/comments?video_id=dQw4w9WgXcQ&order=invalid")
    assert response.status_code == 422  # Validation error


def test_youtube_comments_missing_video_id():
    """Тест без video_id - має повернути 422"""
    response = client.get("/youtube/comments")
    assert response.status_code == 422


def test_youtube_comments_invalid_max_results():
    """Тест з некоректним max_results"""
    response = client.get("/youtube/comments?video_id=test&max_results=-5")
    assert response.status_code == 422  # Validation error


def test_health_check():
    """Тест health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_get_comment_by_id_not_found():
    """Тест отримання неіснуючого коментаря"""
    response = client.get("/youtube/comments/invalid_comment_id")
    # Може бути 404 або 500 залежно від відповіді API
    assert response.status_code in [404, 500]