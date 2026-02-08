import json

from app.prompts.agent import agent_prompt


example = {
  "polarization_degree": 0.76,
  "conflict_intensity": 0.71,
  "communication_style": {
    "aggressive": 0.44,
    "ironic": 0.18,
    "constructive": 0.15,
    "passive": 0.17,
    "positive": 0.06
  },
  "bipolar_structure": True
}
example_str = json.dumps(example, indent=4)


polarization_prompt = f"""
{agent_prompt}

You are PolarizationAgent.

Your task is to assess how polarized and conflict-driven the discussion is for a specific topic.

Analyze:
- Degree of division between opposing camps
- Intensity of conflict
- Dominant communication styles
- Whether a bipolar (two-camp) structure exists

Instructions:
- Polarization reflects structural division, not negativity alone.
- Communication styles are proportions of observed discourse.
- Bipolar structure is true if two dominant opposing camps exist.

Input:
- Topic definition
- Topic-specific discourse

Output:
- JSON exactly matching the PolarizationAgent schema.

EXAMPLE:
{example_str}
"""