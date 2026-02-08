## Input 

The orchestrator listens to the queue and receives data of the following type from RabbitMQ:

```json
{
  "id": "$uuid",
  "source": "youtube",
  "link": "https://www.youtube.com/watch?v=777dBSVj666",
  "time_gap": "2026-01-25..2026-02-01",
  "request": "",
  // For example, a search query or a business request
  "metadata": {
    // Metadata provided by the platform
    "authorDisplayName": "",
    "authorChannelUrl": "",
    "authorChannelId": "",
    "channelId": "",
    "videoId": ""
  },
  "content": {
    // Comment data, threads, and text corpus for analysis in JSON format
    // There is no specification, hierarchy is not mandatory
    // Modern language models will be able to extract useful information
  }
}
```

The object of analysis is a cross-section of public discussion and a multitude of individual responses. 
This data will then be enriched by agents 

## 1. TopicAgent

**Topics + Target**

First of all, the topics are defined.

Identifies and structures the main discussion topics, their hierarchy, and target entities, enriching each topic with categories and keywords for downstream analysis.

**Analyzes:**
- key topics
- topic hierarchy
- discussion target

```json
{
  "id": "$uuid",
  "topics": [
    {
      "topic_id": "$uuid",
      "topic": "pricing_policy_change",  // snake_case, undetermined
      "weight": 0.46,
      "target": "Apple company",  // undetermined
      "categories": ["Business & Economy", "Technology & Digital Life"],  // [categories.md]
      "keywords": ["keyword1", "keyword2"]
    },
    {
      "topic_id": "$uuid",
      "topic": "loss_of_trust",  // snake_case, undetermined
      "weight": 0.29,
      "target": "Apple management",  // undetermined
      "categories": ["Business & Economy"],  // [categories.md]
      "keywords": ["keyword3", "keyword4"]
    }
  ],
  "dominant_topic": "pricing_policy_change"
}
```

## 2. GeoLanguageAgent

**Languages + Countries**

In Parallel to TopicAgent

Infers the probable distribution of languages and countries from text cues, dialect markers, and metadata to support downstream analytics and segmentation.

Useful for analytics. 
While the data collected by country will be inaccurate, it's sometimes possible to extract useful information. 
For example, Austria has its own, slightly different dialect of German. 
A language model can identify this based on markers in speech.

```json
{
  "id": "$uuid",
  "countries": {
    "US": 0.32,
    "unknown": 0.68
  },
  "languages": {
    "en": 0.54,
    "de": 0.31,
    "uk": 0.15
  }
}
```
or
```json
{
  "id": "$uuid",
  "countries": {
    "unknown": 1
  },
  "languages": {
    "en": 1
  }
}
```

## 3. ContextMoodAgent

**Analyzes emotional background**

In Parallel to TopicAgent

Evaluates the conversation’s emotional background, estimating trust level and the distribution of positive, neutral, and negative mood signals for downstream analysis.

```json
{
  "id": "$uuid",
  "trust_level": 0.67,
  "mood": {
    "positive": 0.48,
    "neutral": 0.34,
    "negative": 0.18
  }
}
```

## 4. EmotionAgent

**Emotions + Causes**

EmotionAgent is launched for each topic separately.

Identifies and structures per-topic emotions, estimating their intensity, pinpointing triggers and focus targets, and summarizing dominant feelings for downstream analysis.

**Analyzes:**
- list of emotions
- intensity
- cause (trigger)
- focus (on what/who)

```json
{
  "emotions": [
    {
      "emotion": "Anger",   // [emotions.md]
      "intensity": 0.78,
      "cause": "change_of_company_policy",  // snake_case, undetermined
      "description": "There is description the emotion and the reason in one sentence."
    },
    {
      "emotion": "Disappointment",   // [emotions.md]
      "intensity": 0.62,
      "cause": "change_of_company_policy",  // snake_case, undetermined
      "description": "There is description the emotion and the reason in one sentence."  //undetermined
    }
  ],
  "topic_id": "$uuid",
  "target": "company_decision",
  "topic": "Apple management"
}
```

## 5. StanceAgent

**Position + Indifference**

StanceAgent is launched for each topic separately.

Estimates per-topic stance distribution (support, oppose, neutral, indifferent), measures certainty, and flags indifference to map audience positions for downstream analysis.

**Analyzes:**
- support / opposition / neutral
- degree of certainty
- presence of "I don't care"

```json
{
  "stance_distribution": {
    "support": 0.18,
    "oppose": 0.61,
    "neutral": 0.12,
    "indifferent": 0.09
  },
  "topic_id": "$uuid",
  "target": "company_decision",
  "topic": "Apple management"
}
```

## 6. PolarizationAgent

**Polarization of society + communication style**

PolarizationAgent is launched for each topic separately.

Assesses per-topic polarization, quantifies conflict intensity and communication styles, and detects bipolar structures to reveal how fragmented the discourse is.

**Analyzes:**
- degree of division
- intensity of conflicts
- communication style

```json
{
  "polarization_degree": 0.74,
  "conflict_intensity": 0.69,
  "communication_style": {
    "aggressive": 0.41,
    "ironic": 0.22,
    "constructive": 0.19,
    "passive": 0.18,
    "positive": 0
  },
  "bipolar_structure": true,
  "topic_id": "$uuid",
  "target": "company_decision",
  "topic": "Apple management"
}
```
or
```json
{
  "polarization_degree": 0.09,
  "conflict_intensity": 0,
  "communication_style": {
    "aggressive": 0,
    "ironic": 0,
    "constructive": 0.19,
    "passive": 0.18,
    "positive": 0.63
  },
  "bipolar_structure": false,
  "topic_id": "$uuid",
  "target": "company_decision",
  "topic": "Apple management"
}
```

## 7. AffectiveDimensionsAgent

**Continuous affect (Valence–Arousal–Dominance)**

AffectiveDimensionsAgent is launched for each topic separately.

Measures continuous affect along Valence–Arousal–Dominance axes, providing normalized scores, confidence, and optional temporal or per-topic breakdowns to complement emotion and mood analysis.

**Analyzes:**
- continuous affect axes: valence (pleasant ↔ unpleasant), arousal (excited ↔ calm), dominance (control ↔ submission)
- confidence of estimation
- optional temporal dynamics (windows or segments)
- per-topic and global aggregation

```json
{
  "vad": {
    "valence": 0.63,   // pleasant ↔ unpleasant
    "arousal": 0.41,   // excited ↔ calm
    "dominance": 0.55  // control ↔ submission
  },
  "topic_id": "$uuid",
  "topic": "pricing_policy_change",
  "target": "Apple company"
}
```

## 8. CompetitiveAgent

**Competitive analysis**

CompetitiveAgent is launched for each topic separately.

Maps the competitive context by extracting competitor mentions, comparative sentiment and share of voice, and estimating switching intent and disadvantage signals per topic.

**Analyzes:**
- competitor mentions and share of voice (per competitor)
- comparative sentiment and direction of comparison (who is better/worse and on what)
- switching intent (churn propensity) and reasons
- competitive advantages/disadvantages and triggers

```json
{
  "competitor_mentions": [
    { "name": "Google", "share": 0.18, "sentiment": "positive" },
    { "name": "Microsoft", "share": 0.11, "sentiment": "neutral" }
  ],
  "comparisons": [
    { "aspect": "price", "direction": "competitor_better", "weight": 0.42 },
    { "aspect": "support", "direction": "we_better", "weight": 0.21 }
  ],
  "switching_intent": 0.27,                        // probability of switching away
  "churn_reasons": ["high_price", "slow_support"], // snake_case, reasons extracted from discourse
  "competitive_disadvantage_detected": true,
  "topic_id": "$uuid",
  "topic": "pricing_policy_change",
  "target": "Apple company"
}
```

## Output

MongoDB has two collections:
- `sources`
- `analytics`

The connect between collections is established using the `id` field.
The `sources` collection stores the source data for analysis (`Input`). 
The `analytics` collection stores the data collected by the orchestrator.

**Output Example (Document in the `analytics` collection)**
```json
{
  "id": "$uuid",
  "topics": [
    {
      "topic_id": "$uuid",
      "topic": "pricing_policy_change",
      "weight": 0.46,
      "target": "Apple company",
      "categories": ["Business & Economy", "Technology & Digital Life"],
      "keywords": ["keyword1", "keyword2"],
      "emotions": [
        {
          "emotion": "Anger",
          "intensity": 0.78,
          "cause": "change_of_company_policy",
          "description": "There is description the emotion and the reason in one sentence."
        },
        {
          "emotion": "Disappointment",
          "intensity": 0.62,
          "cause": "change_of_company_policy",
          "description": "There is description the emotion and the reason in one sentence."
        }
      ],
      "stance_distribution": {
        "support": 0.18,
        "oppose": 0.61,
        "neutral": 0.12,
        "indifferent": 0.09
      },
      "polarization_degree": 0.74,
      "conflict_intensity": 0.69,
      "communication_style": {
        "aggressive": 0.41,
        "ironic": 0.22,
        "constructive": 0.19,
        "passive": 0.18,
        "positive": 0
      },
      "bipolar_structure": true,
      "vad": {
        "valence": 0.63,
        "arousal": 0.41,
        "dominance": 0.55
      }
    },
    {
      "topic_id": "$uuid",
      "topic": "loss_of_trust",
      "weight": 0.29,
      "target": "Apple management",
      "categories": ["Business & Economy"],
      "keywords": ["keyword3", "keyword4"],
      "emotions": [
        {
          "emotion": "Anger",
          "intensity": 0.78,
          "cause": "change_of_company_policy",
          "description": "There is description the emotion and the reason in one sentence."
        },
        {
          "emotion": "Disappointment",
          "intensity": 0.62,
          "cause": "change_of_company_policy",
          "description": "There is description the emotion and the reason in one sentence."
        }
      ],
      "stance_distribution": {
        "support": 0.18,
        "oppose": 0.61,
        "neutral": 0.12,
        "indifferent": 0.09
      },
      "polarization_degree": 0.74,
      "conflict_intensity": 0.69,
      "communication_style": {
        "aggressive": 0.41,
        "ironic": 0.22,
        "constructive": 0.19,
        "passive": 0.18,
        "positive": 0
      },
      "bipolar_structure": true,
      "vad": {
        "valence": 0.63,
        "arousal": 0.41,
        "dominance": 0.55
      }
    }
  ],
  "dominant_topic": "pricing_policy_change",
  "countries": {
    "US": 0.32,
    "unknown": 0.68
  },
  "languages": {
    "en": 0.54,
    "de": 0.31,
    "uk": 0.15
  },
  "trust_level": 0.67,
  "mood": {
    "positive": 0.48,
    "neutral": 0.34,
    "negative": 0.18
  }
}
```

