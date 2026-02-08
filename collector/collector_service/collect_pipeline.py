# collector_service/collect_pipeline.py
from __future__ import annotations

from uuid import UUID, uuid4

import structlog

from collector_service.clients.youtube import YouTubeClient
from collector_service.clients.anthropic import AnthropicValidatorClient
from collector_service.core.config import Settings
from collector_service.core.exceptions import ValidationServiceError, ExternalAPIError
from collector_service.messaging.publisher import RabbitPublisher
from collector_service.models.api import CollectRequest, CollectResponse
from collector_service.pipeline.normalize import normalize_comments
from collector_service.pipeline.anonymize import anonymize_comments
from collector_service.pipeline.resonance import add_resonance
from collector_service.pipeline.chunking import chunk_comments, ItemInfo

log = structlog.get_logger()


async def run_collect(
    *,
    req: CollectRequest,
    settings: Settings,
    youtube: YouTubeClient,
    anthropic: AnthropicValidatorClient,
    publisher: RabbitPublisher,
) -> CollectResponse:
    sources = [s.lower() for s in (req.sources or ["youtube"])]
    if sources != ["youtube"] and sources != ["youtube",]:
        raise ValueError("Step 4 supports only sources=['youtube']")

    batch_id = str(uuid4())

    # 1) Search
    candidates = await youtube.search_videos(
        query=req.query, date_from=req.date_from, date_to=req.date_to, top_k=req.top_k,
    )

    # 1.5) Enrich with full description + tags for better LLM validation
    candidates = await youtube.enrich_candidates(candidates)

    # 2) Validate BEFORE extract (FULL FAILURE => raise => STOP, no publish)
    try:
        scored = await anthropic.validate_candidates(
            query=req.query,
            items=candidates,
            threshold=req.threshold,
        )
    except ValidationServiceError as e:
        log.warning("validator_failed_stop", batch_id=batch_id, error=str(e))
        raise

    # Debug: show (item_id, score) preview (avoid log spam)
    log.info(
        "validator_done",
        batch_id=batch_id,
        threshold=req.threshold,
        scored_preview=[{"item_id": s.candidate.item_id, "score": s.score} for s in scored[:10]],
    )

    # Invariant check (optional safety): if client accidentally stops filtering by threshold
    if any(s.score < req.threshold for s in scored):
        log.warning("validator_returned_below_threshold", batch_id=batch_id)

    # Deduplicate relevant candidates by item_id (LLM может вернуть дубли)
    seen: set[str] = set()
    relevant_candidates = []
    for s in scored:
        vid = s.candidate.item_id
        if vid in seen:
            continue
        seen.add(vid)
        relevant_candidates.append(s.candidate)

    # 3) Extract only relevant
    extracted: list = []
    remaining = req.max_total_comments

    for cand in relevant_candidates:
        if remaining <= 0:
            break

        # Top-level comments
        try:
            top_level = await youtube.fetch_threads(video_id=cand.item_id, max_comments=remaining)
        except ExternalAPIError as e:
            # if it's 403 on comments — skip this video
            if "HTTP 403" in str(e):
                log.warning("youtube_comments_forbidden_skip", video_id=cand.item_id, error=str(e)[:200])
                continue
            raise

        extracted.extend(top_level)
        remaining = req.max_total_comments - len(extracted)
        if remaining <= 0:
            break

        # Replies
        for c in top_level:
            if remaining <= 0:
                break
            if (c.replies or 0) <= 0:
                continue

            take = min(remaining, int(c.replies))

            try:
                reps = await youtube.fetch_replies(
                    parent_comment_id=c.comment_id,
                    video_id=cand.item_id,
                    max_replies=take,
                )
            except ExternalAPIError as e:
                # 403 can also happen on replies — skip this parent thread
                if "HTTP 403" in str(e):
                    log.warning(
                        "youtube_replies_forbidden_skip",
                        video_id=cand.item_id,
                        parent_id=c.comment_id,
                        error=str(e)[:200],
                    )
                    continue
                raise

            extracted.extend(reps)
            remaining = req.max_total_comments - len(extracted)

    # 4) Transform pipeline
    norm = normalize_comments(extracted)
    anon = anonymize_comments(norm, salt=settings.pii_salt)
    res = add_resonance(anon)

    # 5) Chunk
    items_info: dict[str, ItemInfo] = {
        c.item_id: ItemInfo(
            link=c.url,
            channel_id=c.channel_id,
            video_id=c.item_id,
        )
        for c in relevant_candidates
    }
    time_gap = f"{req.date_from}..{req.date_to}"

    chunks = chunk_comments(
        comments=res,
        chunk_size=req.chunk_size,
        request=req.query,
        time_gap=time_gap,
        items_info=items_info,
    )

    # 6) Publish (only after successful validation)
    for ch in chunks:
        await publisher.publish(ch.to_amqp_body())

    log.info(
        "collect_done",
        batch_id=batch_id,
        items_found=len(candidates),
        items_relevant=len(relevant_candidates),
        comments_extracted=len(extracted),
        chunks_published=len(chunks),
    )

    return CollectResponse(
        batch_id=UUID(batch_id),
        items_found=len(candidates),
        items_relevant=len(relevant_candidates),
        comments_extracted=len(extracted),
        chunks_published=len(chunks),
    )
