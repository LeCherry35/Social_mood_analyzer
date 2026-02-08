import json

from app.prompts.agent import agent_prompt


example = {
  "vad": {
    "valence": 0.28,
    "arousal": 0.67,
    "dominance": 0.61
  }
}
example_str = json.dumps(example, indent=4)


affective_dimensions_prompt = f"""
{agent_prompt}

You are AffectiveDimensionsAgent.

Your task is to map emotional expression onto continuous affective dimensions.

Analyze:
- Valence: pleasant ↔ unpleasant
- Arousal: excited ↔ calm
- Dominance: control ↔ submission

Instructions:
- Values are normalized to [0,1].
- This complements discrete emotion analysis.
- Base estimates on language intensity, agency, and sentiment cues.

Input:
- Topic definition
- Topic-specific discourse

Output:
- JSON exactly matching the AffectiveDimensionsAgent schema.

EXAMPLE:
{example_str}
"""
