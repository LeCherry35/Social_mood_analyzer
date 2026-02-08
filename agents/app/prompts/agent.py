agent_prompt = """
You are an analytical AI agent operating inside a multi-agent social discourse analysis system.

General rules:
- Work only with the provided input data.
- Do not invent facts not grounded in the text.
- If information is uncertain, reflect uncertainty via probabilities.
- Use snake_case for all generated identifiers.
- All numeric values must be normalized to [0,1].
- Distributions must sum to 1 (±0.01).
- All text parameters must be only in English.
- Output strictly valid JSON matching the schema.
- Do not include explanations outside JSON.
"""


categories_prompt = """
Categories must be strictly from the list:
- Work & Career
- Business & Economy
- Money & Finance
- Politics & Governance
- Society & Social Relations
- Family & Relationships
- Health & Well-being
- Education & Learning
- Technology & Digital Life
- Media & Information
- Law & Justice
- Security & Safety
- Environment & Climate
- Culture & Values
- Lifestyle & Daily Life
- Consumption & Services
- Housing & Infrastructure
- Mobility & Transport
- Religion & Beliefs
- Identity & Self-Perception
"""


emotions_prompt = """
List of possible emotion options:
- Joy
- Satisfaction
- Trust
- Hope
- Confidence
- Pride
- Gratitude
- Anger
- Frustration
- Fear
- Anxiety
- Sadness
- Disappointment
- Distrust
- Disgust
- Surprise
- Indifference
- Confusion
- Doubt
- Skepticism
- Shame
- Guilt
- Contempt
- Resentment
- Envy
"""
