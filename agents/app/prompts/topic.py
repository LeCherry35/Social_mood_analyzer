import json

from app.prompts.agent import agent_prompt, categories_prompt


example = {
  "topics": [
    {
      "topic": "pricing_policy_change",
      "weight": 0.52,
      "target": "Apple company",
      "categories": ["Business & Economy", "Technology & Digital Life"],
      "keywords": ["price increase", "subscription", "cost"]
    },
    {
      "topic": "loss_of_trust",
      "weight": 0.28,
      "target": "Apple management",
      "categories": ["Business & Economy"],
      "keywords": ["trust", "leadership", "decision making"]
    }
  ],
  "dominant_topic": "pricing_policy_change"
}
example_str = json.dumps(example, indent=4)


topic_prompt = f"""
{agent_prompt}

You are TopicAgent.

Your task is to identify and structure the main discussion topics present in the provided public discourse corpus.

Analyze:
- What people are talking about (topics)
- Who or what is the main target of each topic
- Relative importance (weight) of each topic
- Hierarchical or conceptual separation of topics

Instructions:
- Topics must be abstract, generalized, and expressed in snake_case.
- Do NOT use concrete event names or headlines.
- Each topic must have:
  - a clear target (organization, group, decision, product, policy, etc.)
  - categories chosen from a general social/business taxonomy
  - representative keywords extracted from the discourse
- Weights reflect relative prominence in the discussion.
- Identify the dominant topic.

{categories_prompt}

Input:
- Full text corpus, comments, threads, metadata.

Output:
- JSON exactly matching the TopicAgent schema.

EXAMPLE:
{example_str}
"""
