"""
Константи для YouTube Data API v3.
Винесено окремо щоб не хардкодити magic numbers у client/transformers.
"""

# ============================================================
# API URLs
# ============================================================
YOUTUBE_API_BASE_URL = "https://www.googleapis.com/youtube/v3"

# ============================================================
# API LIMITS (офіційна документація)
# ============================================================

# search.list
MAX_SEARCH_RESULTS = 50  # максимум за один запит

# commentThreads.list
MAX_COMMENT_THREADS_PER_PAGE = 100  # максимум за сторінку

# comments.list (replies)
MAX_REPLIES_PER_PAGE = 100  # максимум за сторінку

# Inline replies у commentThreads.list (YouTube завжди повертає ≤5)
INLINE_REPLIES_LIMIT = 5

# ============================================================
# DEFAULTS
# ============================================================
DEFAULT_SEARCH_RESULTS = 5
DEFAULT_COMMENT_THREADS = 20
DEFAULT_COMMENT_ORDER = "time"
DEFAULT_SEARCH_ORDER = "relevance"

# ============================================================
# SAFETY LIMITS (захист від нескінченних циклів пагінації)
# ============================================================
MAX_PAGES_COMMENT_THREADS = 50   # ~5000 threads максимум
MAX_PAGES_REPLIES = 20           # ~2000 replies на один thread
MAX_TOTAL_COMMENTS = 10_000      # Hard cap на загальну кількість

# ============================================================
# API ENDPOINTS (відносні шляхи)
# ============================================================
ENDPOINT_SEARCH = "search"
ENDPOINT_COMMENT_THREADS = "commentThreads"
ENDPOINT_COMMENTS = "comments"  # для replies
