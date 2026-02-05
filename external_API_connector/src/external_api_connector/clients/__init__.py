# src/external_api_connector/clients/__init__.py

"""
API Clients для зовнішніх платформ.
"""

from .base_client import BaseAPIClient, APIClientError
from .youtube_client import YouTubeClient
from .facebook_client import FacebookClient

__all__ = [
    "BaseAPIClient",
    "APIClientError",
    "YouTubeClient",
    "FacebookClient",
]