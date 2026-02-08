from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Optional

import structlog

from collector_service.clients.base import BaseHTTPClient
from collector_service.core.config import Settings
from collector_service.core.exceptions import ExternalAPIError
from collector_service.models.domain import CandidateItem, CommentItem, ensure_utc

log = structlog.get_logger()


class YouTubeClient(BaseHTTPClient):
    def __init__(self, *, settings: Settings):
        super().__init__(settings=settings, timeout_sec=settings.youtube_timeout_sec)
        self._base = settings.youtube_base_url.rstrip("/")
        self._key = settings.youtube_api_key

    def _auth_params(self) -> dict:
        if not self._key:
            raise ExternalAPIError("YOUTUBE_API_KEY is empty")
        return {"key": self._key}

    async def search_videos(self, *, query: str, date_from: str, date_to: str, top_k: int) -> list[CandidateItem]:
        after_dt = datetime.combine(date.fromisoformat(date_from), datetime.min.time(), tzinfo=timezone.utc)
        before_dt = datetime.combine(date.fromisoformat(date_to), datetime.max.time(), tzinfo=timezone.utc)
        params = {
            "part": "snippet",
            "q": query,
            "type": "video",
            "order": "date",
            "maxResults": min(50, max(1, top_k)),
            "publishedAfter": after_dt.isoformat().replace("+00:00", "Z"),
            "publishedBefore": before_dt.isoformat().replace("+00:00", "Z"),
            **self._auth_params(),
        }

        url = f"{self._base}/search"

        @self._retry()
        async def _call():
            return await self._get_json(url, params=params)

        data = await _call()

        items = data.get("items", [])
        out: list[CandidateItem] = []

        for it in items[:top_k]:
            vid = (it.get("id") or {}).get("videoId")
            sn = it.get("snippet") or {}
            if not vid:
                continue

            published = sn.get("publishedAt") or ""
            try:
                dt = ensure_utc(datetime.fromisoformat(published.replace("Z", "+00:00")))
            except Exception:
                dt = datetime.now(timezone.utc)

            out.append(
                CandidateItem(
                    source="youtube",
                    item_id=vid,
                    url=f"https://www.youtube.com/watch?v={vid}",
                    title=sn.get("title") or "",
                    published_at=dt,
                    channel_id=sn.get("channelId") or "",
                )
            )

        log.info("youtube_search_done", query=query, found=len(out))
        return out

    async def enrich_candidates(self, candidates: list[CandidateItem]) -> list[CandidateItem]:
        """Fetch full description + tags via /videos endpoint (batch, up to 50 ids)."""
        if not candidates:
            return candidates

        ids = [c.item_id for c in candidates]
        # YouTube /videos accepts up to 50 ids per call
        details: dict[str, dict] = {}
        for i in range(0, len(ids), 50):
            batch_ids = ids[i : i + 50]
            params = {
                "part": "snippet",
                "id": ",".join(batch_ids),
                **self._auth_params(),
            }
            url = f"{self._base}/videos"

            @self._retry()
            async def _call():
                return await self._get_json(url, params=params)

            data = await _call()
            for it in data.get("items", []):
                vid = it.get("id") or ""
                sn = it.get("snippet") or {}
                details[vid] = {
                    "description": sn.get("description") or "",
                    "tags": tuple(sn.get("tags") or []),
                }

        enriched = []
        for c in candidates:
            d = details.get(c.item_id, {})
            enriched.append(
                CandidateItem(
                    source=c.source,
                    item_id=c.item_id,
                    url=c.url,
                    title=c.title,
                    published_at=c.published_at,
                    channel_id=c.channel_id,
                    description=d.get("description", ""),
                    tags=d.get("tags", ()),
                )
            )

        log.info("youtube_enrich_done", enriched=len(enriched))
        return enriched

    async def fetch_threads(self, *, video_id: str, max_comments: int) -> list[CommentItem]:
        url = f"{self._base}/commentThreads"
        out: list[CommentItem] = []
        page_token: Optional[str] = None

        while len(out) < max_comments:
            params = {
                "part": "snippet",
                "videoId": video_id,
                "maxResults": 100,
                "textFormat": "plainText",
                **self._auth_params(),
            }
            if page_token:
                params["pageToken"] = page_token

            @self._retry()
            async def _call():
                return await self._get_json(url, params=params)

            data = await _call()

            items = data.get("items", [])
            for it in items:
                # correct path: item.snippet.topLevelComment.id + item.snippet.topLevelComment.snippet.*
                top = (it.get("snippet") or {}).get("topLevelComment") or {}
                top_sn = (top.get("snippet") or {})

                comment_id = top.get("id") or it.get("id") or ""
                if not comment_id:
                    continue

                text = top_sn.get("textDisplay") or ""
                author = top_sn.get("authorDisplayName") or ""
                created = top_sn.get("publishedAt") or ""
                try:
                    dt = ensure_utc(datetime.fromisoformat(created.replace("Z", "+00:00")))
                except Exception:
                    dt = datetime.now(timezone.utc)

                replies_cnt = int((it.get("snippet") or {}).get("totalReplyCount") or 0)
                likes = int(top_sn.get("likeCount") or 0)

                out.append(
                    CommentItem(
                        source="youtube",
                        item_id=video_id,
                        comment_id=comment_id,
                        parent_id=None,
                        author=author,
                        text=text,
                        created_at=dt,
                        reactions=likes,
                        replies=replies_cnt,
                        author_channel_url=top_sn.get("authorChannelUrl") or "",
                        author_channel_id=(top_sn.get("authorChannelId") or {}).get("value") or "",
                    )
                )
                if len(out) >= max_comments:
                    break

            page_token = data.get("nextPageToken")
            if not page_token:
                break

        return out

    async def fetch_replies(self, *, parent_comment_id: str, video_id: str, max_replies: int) -> list[CommentItem]:
        url = f"{self._base}/comments"
        out: list[CommentItem] = []
        page_token: Optional[str] = None

        while len(out) < max_replies:
            params = {
                "part": "snippet",
                "parentId": parent_comment_id,
                "maxResults": 100,
                "textFormat": "plainText",
                **self._auth_params(),
            }
            if page_token:
                params["pageToken"] = page_token

            @self._retry()
            async def _call():
                return await self._get_json(url, params=params)

            data = await _call()

            items = data.get("items", [])
            for it in items:
                sn = it.get("snippet") or {}
                comment_id = it.get("id") or ""
                if not comment_id:
                    continue

                text = sn.get("textDisplay") or ""
                author = sn.get("authorDisplayName") or ""
                created = sn.get("publishedAt") or ""
                try:
                    dt = ensure_utc(datetime.fromisoformat(created.replace("Z", "+00:00")))
                except Exception:
                    dt = datetime.now(timezone.utc)

                likes = int(sn.get("likeCount") or 0)

                out.append(
                    CommentItem(
                        source="youtube",
                        item_id=video_id,
                        comment_id=comment_id,
                        parent_id=parent_comment_id,
                        author=author,
                        text=text,
                        created_at=dt,
                        reactions=likes,
                        replies=0,
                        author_channel_url=sn.get("authorChannelUrl") or "",
                        author_channel_id=(sn.get("authorChannelId") or {}).get("value") or "",
                    )
                )
                if len(out) >= max_replies:
                    break

            page_token = data.get("nextPageToken")
            if not page_token:
                break

        return out
