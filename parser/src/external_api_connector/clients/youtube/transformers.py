"""
Трансформація YouTube моделей → MessageEnvelope (RabbitMQ формат).

Єдина відповідальність: маппінг між доменами.
Не робить HTTP запитів, не знає про API.
"""

from typing import List

from external_api_connector.models.youtube import YouTubeComment, YouTubeCommentThread
from external_api_connector.models.rabbitmq import (
    MessageEnvelope,
    CommentContent,
    CommentMetadata,
)


def comment_to_envelope(
    comment: YouTubeComment,
    search_query: str,
    is_reply: bool = False,
    reply_depth: int = 0,
) -> MessageEnvelope:
    """
    Конвертує один YouTubeComment у MessageEnvelope.

    Args:
        comment: Типізований коментар з YouTube
        search_query: Оригінальний пошуковий запит
        is_reply: Чи є відповіддю на інший коментар
        reply_depth: Рівень вкладеності (0 = top-level)

    Returns:
        MessageEnvelope готовий для RabbitMQ
    """
    return MessageEnvelope(
        source="youtube",
        link=f"https://www.youtube.com/watch?v={comment.video_id}",
        published_at=comment.published_at,
        search_query=search_query,
        is_reply=is_reply,
        reply_depth=reply_depth,
        metadata=CommentMetadata(
            author_display_name=comment.author_display_name,
            author_channel_url=comment.author_channel_url,
            author_channel_id=comment.author_channel_id,
            video_id=comment.video_id,
            platform_comment_id=comment.comment_id,
            parent_comment_id=comment.parent_id,
        ),
        content=CommentContent(
            text=comment.text,
            author=comment.author_display_name,
            like_count=comment.like_count,
        ),
    )


def threads_to_envelopes(
    threads: List[YouTubeCommentThread],
    search_query: str,
) -> List[MessageEnvelope]:
    """
    Конвертує список YouTubeCommentThread у плоский список MessageEnvelope.

    Порядок: top_comment → replies для кожного thread.

    Args:
        threads: Список threads з повними replies
        search_query: Оригінальний пошуковий запит

    Returns:
        Плоский список MessageEnvelope (top-level + replies)
    """
    envelopes: List[MessageEnvelope] = []

    for thread in threads:
        # Top-level коментар
        envelopes.append(comment_to_envelope(
            comment=thread.top_comment,
            search_query=search_query,
            is_reply=False,
            reply_depth=0,
        ))

        # Replies
        for reply in thread.replies:
            envelopes.append(comment_to_envelope(
                comment=reply,
                search_query=search_query,
                is_reply=True,
                reply_depth=1,
            ))

    return envelopes
