"""Phase 1.3 — datetime_utils."""

from external_api_connector.utils.datetime_utils import normalize_to_utc, utc_now_iso


class TestNormalizeToUtc:

    def test_none(self):
        assert normalize_to_utc(None) is None

    def test_empty(self):
        assert normalize_to_utc("") is None

    def test_date_only(self):
        assert normalize_to_utc("2026-01-25") == "2026-01-25T00:00:00Z"

    def test_already_utc(self):
        assert normalize_to_utc("2026-01-25T10:30:00Z") == "2026-01-25T10:30:00Z"

    def test_positive_offset(self):
        assert normalize_to_utc("2026-01-25T10:30:00+02:00") == "2026-01-25T08:30:00Z"

    def test_negative_offset(self):
        assert normalize_to_utc("2026-01-25T10:30:00-05:00") == "2026-01-25T15:30:00Z"

    def test_milliseconds_stripped(self):
        assert normalize_to_utc("2026-01-25T10:30:00.123Z") == "2026-01-25T10:30:00Z"

    def test_microseconds_stripped(self):
        assert normalize_to_utc("2026-01-25T10:30:00.123456Z") == "2026-01-25T10:30:00Z"

    def test_no_tz_treated_as_utc(self):
        assert normalize_to_utc("2026-01-25T10:30:00") == "2026-01-25T10:30:00Z"

    def test_whitespace_stripped(self):
        assert normalize_to_utc("  2026-01-25  ") == "2026-01-25T00:00:00Z"


class TestUtcNowIso:

    def test_format(self):
        result = utc_now_iso()
        assert result.endswith("Z")
        assert "T" in result
        assert len(result) == 20
