"""
Константи для Facebook Scraper API (RapidAPI).
"""

# ============================================================
# API URLs
# ============================================================
FACEBOOK_API_BASE_URL = "https://facebook-scraper3.p.rapidapi.com"
FACEBOOK_RAPIDAPI_HOST = "facebook-scraper3.p.rapidapi.com"

# ============================================================
# API ENDPOINTS (відносні шляхи)
# ============================================================
ENDPOINT_SEARCH_POSTS = "search/posts"
ENDPOINT_POST_COMMENTS = "post/comments"

# ============================================================
# DEFAULTS
# ============================================================
DEFAULT_MAX_POSTS = 10
DEFAULT_MAX_COMMENTS = 50

# ============================================================
# SAFETY LIMITS
# ============================================================
MAX_POSTS_PER_REQUEST = 100
MAX_COMMENTS_PER_REQUEST = 100
