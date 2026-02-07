"""Phase 1.5 — MessageFactory."""

import json
from external_api_connector.infrastructure.messaging.message_factory import (
    MessageFactory, PreparedMessage,
)


class TestPrepare:

    def setup_method(self):
        self.factory = MessageFactory(default_routing_key="comments.ingest")

    def test_single(self, sample_envelope):
        p = self.factory.prepare(sample_envelope)
        assert isinstance(p, PreparedMessage)
        assert isinstance(p.body, bytes)
        parsed = json.loads(p.body)
        assert parsed["source"] == "youtube"
        assert parsed["content"]["text"] == "Great video!"
        assert p.message_id == sample_envelope.message_id
        assert p.routing_key == "comments.ingest"

    def test_headers(self, sample_envelope):
        p = self.factory.prepare(sample_envelope)
        assert p.headers["schema_version"] == "1.0.0"
        assert p.headers["source"] == "youtube"
        assert p.headers["is_reply"] is False

    def test_routing_key_override(self, sample_envelope):
        p = self.factory.prepare(sample_envelope, routing_key="custom.key")
        assert p.routing_key == "custom.key"


class TestBatch:

    def setup_method(self):
        self.factory = MessageFactory()

    def test_batch(self, sample_envelope):
        prepared = self.factory.prepare_batch([sample_envelope, sample_envelope])
        assert len(prepared) == 2

    def test_from_result(self, sample_collection_result):
        prepared = self.factory.prepare_from_result(sample_collection_result)
        assert len(prepared) == 1
        assert json.loads(prepared[0].body)["source"] == "youtube"
