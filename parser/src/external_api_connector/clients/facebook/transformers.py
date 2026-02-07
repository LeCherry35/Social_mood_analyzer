"""
Трансформація Facebook моделей → MessageEnvelope (RabbitMQ формат).

Аналогічно youtube/transformers.py — єдина відповідальність: маппінг між доменами.
"""

from typing import List

from external_api_connector.models.facebook import FacebookComment
from external_api_connector.models.rabbitmq import (
    MessageEnvelope,
    CommentContent,
    CommentMetadata,
)


def fb_comment_to_envelope(
    comment: FacebookComment,
    search_query: str,
    post_url: str = "",
    is_reply: bool = False,
    reply_depth: int = 0,
) -> MessageEnvelope:
    """
    Конвертує один FacebookComment у MessageEnvelope.

    Args:
        comment: Типізований коментар з Facebook
        search_query: Оригінальний пошуковий запит
        post_url: URL поста (для link у envelope)
        is_reply: Чи є відповіддю
        reply_depth: Рівень вкладеності

    Returns:
        MessageEnvelope готовий для RabbitMQ
    """
    link = post_url or (
        f"https://www.facebook.com/{comment.post_id}" if comment.post_id else ""
    )

    return MessageEnvelope(
        source="facebook",
        link=link,
        published_at=comment.published_at,
        search_query=search_query,
        is_reply=is_reply,
        reply_depth=reply_depth,
        metadata=CommentMetadata(
            author_display_name=comment.author_display_name,
            author_channel_id=comment.author_id,
            platform_comment_id=comment.comment_id,
            parent_comment_id=comment.parent_id,
            extra={"post_id": comment.post_id},
        ),
        content=CommentContent(
            text=comment.text,
            author=comment.author_display_name,
            like_count=comment.like_count,
        ),
    )


def fb_comments_to_envelopes(
    comments: List[FacebookComment],
    search_query: str,
    post_url: str = "",
) -> List[MessageEnvelope]:
    """
    Конвертує список FacebookComment у список MessageEnvelope.

    Визначає is_reply за наявністю parent_id.

    Args:
        comments: Список коментарів
        search_query: Пошуковий запит
        post_url: URL поста

    Returns:
        Список MessageEnvelope
    """
    envelopes: List[MessageEnvelope] = []

    for comment in comments:
        is_reply = bool(comment.parent_id)
        envelopes.append(fb_comment_to_envelope(
            comment=comment,
            search_query=search_query,
            post_url=post_url,
            is_reply=is_reply,
            reply_depth=1 if is_reply else 0,
        ))

    return envelopes
