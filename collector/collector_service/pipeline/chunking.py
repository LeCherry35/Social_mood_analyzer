from __future__ import annotations

from dataclasses import dataclass
from typing import List
from uuid import uuid4

from collector_service.models.domain import CommentItem
from collector_service.models.messaging import ChunkMessage, comment_to_payload


@dataclass(frozen=True)
class ItemInfo:
    """Video-level info needed to build comment metadata."""
    link: str  # full URL
    channel_id: str
    video_id: str


def chunk_comments(
    *,
    comments: List[CommentItem],
    chunk_size: int,
    request: str,
    time_gap: str,
    items_info: dict[str, ItemInfo],  # item_id -> ItemInfo
) -> List[ChunkMessage]:
    if chunk_size < 200:
        raise ValueError("chunk_size too small (min 200)")

    # Групуємо по (source, item_id), щоб чанки були логічно однорідні
    groups: dict[tuple[str, str], list[CommentItem]] = {}
    for c in comments:
        groups.setdefault((c.source, c.item_id), []).append(c)

    out: list[ChunkMessage] = []

    for (source, item_id), items in groups.items():
        info = items_info.get(item_id)
        link = info.link if info else ""

        current: list[dict] = []
        current_len = 0

        for c in items:
            payload = comment_to_payload(c, link=link)
            text = payload["content"].get("text") or ""
            # оцінюємо "вагу" як довжину тексту + невеликий оверхед на json-ключі
            approx = len(text) + 200  # більший оверхед через вкладену структуру

            # якщо один коментар сам по собі більший за chunk_size — ріжемо текст
            if approx > chunk_size:
                max_text = max(1, chunk_size - 200)
                parts = [text[i : i + max_text] for i in range(0, len(text), max_text)]
                for part in parts:
                    p2 = {
                        "metadata": dict(payload["metadata"]),
                        "content": dict(payload["content"]),
                    }
                    p2["content"]["text"] = part
                    out.append(
                        ChunkMessage(
                            chunk_id=str(uuid4()),
                            source=source,
                            time_gap=time_gap,
                            request=request,
                            comments=[p2],
                        )
                    )
                continue

            # стандартний акумулятор
            if current_len + approx > chunk_size and current:
                out.append(
                    ChunkMessage(
                        chunk_id=str(uuid4()),
                        source=source,
                        time_gap=time_gap,
                        request=request,
                        comments=current,
                    )
                )
                current = []
                current_len = 0

            current.append(payload)
            current_len += approx

        if current:
            out.append(
                ChunkMessage(
                    chunk_id=str(uuid4()),
                    source=source,
                    time_gap=time_gap,
                    request=request,
                    comments=current,
                )
            )

    return out
