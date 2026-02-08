import pytest
import httpx

from collector_service.core.resilience import retry_on_transient
from collector_service.core.exceptions import ExternalAPIError


@pytest.mark.asyncio
async def test_retry_on_429_then_success():
    calls = {"n": 0}

    @retry_on_transient(max_attempts=3, backoff_base_ms=1, backoff_max_ms=2)
    async def fn():
        calls["n"] += 1
        if calls["n"] < 2:
            r = httpx.Response(429, headers={"Retry-After": "0"})
            raise httpx.HTTPStatusError("rate limited", request=httpx.Request("GET", "x"), response=r)
        return "ok"

    out = await fn()
    assert out == "ok"
    assert calls["n"] == 2


@pytest.mark.asyncio
async def test_retry_exhausts_on_5xx():
    calls = {"n": 0}

    @retry_on_transient(max_attempts=2, backoff_base_ms=1, backoff_max_ms=2)
    async def fn():
        calls["n"] += 1
        r = httpx.Response(503)
        raise httpx.HTTPStatusError("boom", request=httpx.Request("GET", "x"), response=r)

    with pytest.raises(ExternalAPIError):
        await fn()
    assert calls["n"] == 2
