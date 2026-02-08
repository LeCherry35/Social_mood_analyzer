import json
from typing import Any, Dict

from fastapi import Request

from app.core.dependencies import get_llm_client
from app.utils import llm_call
from app.schemas import SecondStepPayload, FirstStepPayload


class Agent:
    """Base agent with shared LLM client and llm_call utility."""

    def __init__(self, request: Request) -> None:
        self.llm_client = get_llm_client(request)
        self.llm_call = llm_call

    @staticmethod
    def _get_json_from_llm_reply(reply: str) -> dict:
        json_data = {}
        try:
            # Find the first and last curly brackets
            start = reply.find('{')
            end = reply.rfind('}')

            # If curly braces are found, extract their contents
            if start != -1 and end != -1:
                json_data = reply[start:end + 1]
                json_data = json.loads(json_data)  # Parsing JSON
        except (json.JSONDecodeError, ValueError) as e:
            json_data = {}
        return json_data

    async def topic_processing(
            self,
            payload: SecondStepPayload,
            prompt: str
    ) -> Dict[str, Any]:
        topic_name = payload.topic.get("topic")
        target = payload.topic.get("target")
        topic_id = payload.topic_id
        content = payload.content

        result = {
            "topic_id": topic_id,
            "topic": topic_name,
            "target": target
        }

        llm_response = await self.llm_call(
            self.llm_client,
            messages=[
                {"role": "user", "content": prompt},
                {"role": "user", "content": f"Target: {target}\nTopic: {topic_name}\n\nContent: {content}"},
            ]
        )
        llm_response = self._get_json_from_llm_reply(llm_response)
        result.update(llm_response)
        return result

    async def frame_processing(
            self,
            payload: FirstStepPayload,
            prompt: str
    ) -> Dict[str, Any]:
        frame_id = payload.id
        content = payload.content

        result = {"id": frame_id}

        llm_response = await self.llm_call(
            self.llm_client,
            messages=[
                {"role": "user", "content": prompt},
                {"role": "user", "content": f"Content: {content}"},
            ]
        )
        llm_response = self._get_json_from_llm_reply(llm_response)
        result.update(llm_response)
        return result
