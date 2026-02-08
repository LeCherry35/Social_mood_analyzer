from __future__ import annotations

import hashlib
import re
from typing import Iterable

from collector_service.models.domain import CommentItem


_email_re = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
_phone_re = re.compile(r"(\+?\d[\d\s().-]{7,}\d)")
_url_re = re.compile(r"https?://\S+")
_telegram_re = re.compile(r"@\w{3,}")


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def strip_pii(text: str) -> str:
    t = text
    t = _url_re.sub("[link]", t)
    t = _email_re.sub("[email]", t)
    t = _phone_re.sub("[phone]", t)
    t = _telegram_re.sub("[handle]", t)
    return t


def anonymize_comment(c: CommentItem, *, salt: str) -> CommentItem:
    # author_hash = SHA256(author + salt), author поле можна залишити порожнім
    author = c.author or ""
    author_hash = sha256_hex(author + "|" + salt)
    text = strip_pii(c.text or "")
    # прибираємо автора повністю (щоб не було витоку PII)
    return c.with_updates(author="", author_hash=author_hash, text=text)


def anonymize_comments(comments: Iterable[CommentItem], *, salt: str) -> list[CommentItem]:
    return [anonymize_comment(c, salt=salt) for c in comments]
