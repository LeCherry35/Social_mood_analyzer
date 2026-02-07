"""Phase 1.7 — FacebookClient з мокованим HTTP (respx)."""

import pytest
import respx
from httpx import Response

from external_api_connector.clients.facebook.client import FacebookClient
from external_api_connector.core.exceptions import APIClientError

FB_BASE = "https://facebook-scraper3.p.rapidapi.com"


@pytest.fixture
def fb_client():
    return FacebookClient(api_key="fake-rapid-key", timeout=5.0)


class TestSearchPosts:

    @respx.mock
    @pytest.mark.asyncio
    async def test_happy_path(self, fb_client):
        respx.get(f"{FB_BASE}/search/posts").mock(return_value=Response(200, json={
            "results": [{
                "post_id": "p1",
                "message": "Hello world",
                "timestamp": 1770224400,
                "author": {"id": "a1", "name": "Author"},
                "url": "https://facebook.com/p1",
                "reactions_count": 10,
                "comments_count": 5,
                "reshare_count": 2,
            }]
        }))
        posts = await fb_client.search_posts(query="test", max_results=5)
        assert len(posts) == 1
        assert posts[0].post_id == "p1"
        assert posts[0].text == "Hello world"
        assert posts[0].author.name == "Author"

    @respx.mock
    @pytest.mark.asyncio
    async def test_empty_response(self, fb_client):
        respx.get(f"{FB_BASE}/search/posts").mock(
            return_value=Response(200, json={"results": []})
        )
        assert await fb_client.search_posts(query="nothing") == []

    @respx.mock
    @pytest.mark.asyncio
    async def test_unexpected_type(self, fb_client):
        """Якщо API повертає не dict — порожній список."""
        respx.get(f"{FB_BASE}/search/posts").mock(
            return_value=Response(200, json="not a dict")
        )
        assert await fb_client.search_posts(query="q") == []


class TestGetPostComments:

    @respx.mock
    @pytest.mark.asyncio
    async def test_comments_format(self, fb_client):
        """Формат: {"comments": [...]}"""
        respx.get(f"{FB_BASE}/post/comments").mock(return_value=Response(200, json={
            "comments": [{
                "comment_id": "c1",
                "text": "Nice!",
                "author": {"id": "u1", "name": "User1"},
                "timestamp": 1770224400,
                "parent_id": "",
            }]
        }))
        comments = await fb_client.get_post_comments(post_id="p1")
        assert len(comments) == 1
        assert comments[0].comment_id == "c1"
        assert comments[0].text == "Nice!"

    @respx.mock
    @pytest.mark.asyncio
    async def test_results_format(self, fb_client):
        """Формат: {"results": [...]}"""
        respx.get(f"{FB_BASE}/post/comments").mock(return_value=Response(200, json={
            "results": [{
                "id": "c2",
                "message": "Cool",
                "author": {"id": "u2", "name": "User2"},
            }]
        }))
        comments = await fb_client.get_post_comments(post_id="p1")
        assert len(comments) == 1
        assert comments[0].comment_id == "c2"
        assert comments[0].text == "Cool"

    @respx.mock
    @pytest.mark.asyncio
    async def test_list_format(self, fb_client):
        """Формат: прямий список [...]"""
        respx.get(f"{FB_BASE}/post/comments").mock(return_value=Response(200, json=[
            {"comment_id": "c3", "text": "Direct list", "author": "Anon"},
        ]))
        comments = await fb_client.get_post_comments(post_id="p1")
        assert len(comments) == 1
        assert comments[0].text == "Direct list"
        assert comments[0].author_display_name == "Anon"

    @respx.mock
    @pytest.mark.asyncio
    async def test_empty_dict(self, fb_client):
        respx.get(f"{FB_BASE}/post/comments").mock(
            return_value=Response(200, json={})
        )
        assert await fb_client.get_post_comments(post_id="p1") == []


class TestFBClientGuards:

    def test_empty_api_key(self):
        with pytest.raises(APIClientError, match="API key is required"):
            FacebookClient(api_key="")
