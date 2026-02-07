// Mock analytics data for dashboard
// Each object represents analysis of a different comment section/thread but about the same topic
export const mockAnalyticsData = [
  {
    "id": "insight-001",
    "topics": [
      {
        "topic_id": "topic-001a",
        "topic": "pricing_policy_change",
        "weight": 0.46,
        "target": "Apple company",
        "categories": ["Business & Economy", "Technology & Digital Life"],
        "keywords": ["price_hike", "subscription_fees"],
        "emotions": [
          {
            "emotion": "Anger",
            "intensity": 0.78,
            "cause": "change_of_company_policy",
            "description": "Users express anger over unexpected price increases that violate prior commitments."
          },
          {
            "emotion": "Disappointment",
            "intensity": 0.62,
            "cause": "change_of_company_policy",
            "description": "Disappointment stems from Apple's shift away from value-driven pricing."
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
        "topic_id": "topic-001b",
        "topic": "loss_of_trust",
        "weight": 0.29,
        "target": "Apple management",
        "categories": ["Business & Economy"],
        "keywords": ["broken_promises", "corporate_greed"],
        "emotions": [
          {
            "emotion": "Anger",
            "intensity": 0.78,
            "cause": "change_of_company_policy",
            "description": "Anger arises from perceived betrayal by leadership on long-standing pricing assurances."
          },
          {
            "emotion": "Disappointment",
            "intensity": 0.62,
            "cause": "change_of_company_policy",
            "description": "Users feel let down by management's focus on profits over customer loyalty."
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
  },
  {
    "id": "insight-002",
    "topics": [
      {
        "topic_id": "topic-002a",
        "topic": "product_quality_decline",
        "weight": 0.52,
        "target": "Apple hardware",
        "categories": ["Technology & Digital Life"],
        "keywords": ["battery_life", "build_quality"],
        "emotions": [
          {
            "emotion": "Frustration",
            "intensity": 0.71,
            "cause": "declining_hardware_quality",
            "description": "Frustration builds from rapid battery degradation in new models."
          },
          {
            "emotion": "Disgust",
            "intensity": 0.55,
            "cause": "declining_hardware_quality",
            "description": "Disgust at plastic-like materials replacing premium finishes."
          }
        ],
        "stance_distribution": {
          "support": 0.12,
          "oppose": 0.68,
          "neutral": 0.15,
          "indifferent": 0.05
        },
        "polarization_degree": 0.82,
        "conflict_intensity": 0.76,
        "communication_style": {
          "aggressive": 0.48,
          "ironic": 0.28,
          "constructive": 0.15,
          "passive": 0.09,
          "positive": 0
        },
        "bipolar_structure": true,
        "vad": {
          "valence": 0.41,
          "arousal": 0.67,
          "dominance": 0.38
        }
      }
    ],
    "dominant_topic": "product_quality_decline",
    "countries": {
      "US": 0.45,
      "CA": 0.23,
      "unknown": 0.32
    },
    "languages": {
      "en": 0.72,
      "fr": 0.18,
      "es": 0.10
    },
    "trust_level": 0.42,
    "mood": {
      "positive": 0.15,
      "neutral": 0.28,
      "negative": 0.57
    }
  },
  {
    "id": "insight-003",
    "topics": [
      {
        "topic_id": "topic-003a",
        "topic": "privacy_concerns",
        "weight": 0.61,
        "target": "Apple privacy team",
        "categories": ["Technology & Digital Life", "Ethics"],
        "keywords": ["data_sharing", "tracking"],
        "emotions": [
          {
            "emotion": "Fear",
            "intensity": 0.69,
            "cause": "privacy_policy_change",
            "description": "Fear of personal data being shared despite privacy marketing."
          },
          {
            "emotion": "Betrayal",
            "intensity": 0.58,
            "cause": "privacy_policy_change",
            "description": "Betrayal felt when privacy promises don't match actual practices."
          }
        ],
        "stance_distribution": {
          "support": 0.08,
          "oppose": 0.74,
          "neutral": 0.13,
          "indifferent": 0.05
        },
        "polarization_degree": 0.88,
        "conflict_intensity": 0.81,
        "communication_style": {
          "aggressive": 0.35,
          "ironic": 0.31,
          "constructive": 0.22,
          "passive": 0.12,
          "positive": 0
        },
        "bipolar_structure": false,
        "vad": {
          "valence": 0.29,
          "arousal": 0.73,
          "dominance": 0.44
        }
      },
      {
        "topic_id": "topic-003b",
        "topic": "feature_removal",
        "weight": 0.22,
        "target": "iOS development",
        "categories": ["Technology & Digital Life"],
        "keywords": ["headphone_jack", "charger_port"],
        "emotions": [
          {
            "emotion": "Annoyance",
            "intensity": 0.64,
            "cause": "feature_removal",
            "description": "Annoyance at removal of practical features for thin design."
          }
        ],
        "stance_distribution": {
          "support": 0.21,
          "oppose": 0.54,
          "neutral": 0.19,
          "indifferent": 0.06
        },
        "polarization_degree": 0.65,
        "conflict_intensity": 0.58,
        "communication_style": {
          "aggressive": 0.29,
          "ironic": 0.37,
          "constructive": 0.24,
          "passive": 0.10,
          "positive": 0
        },
        "bipolar_structure": true,
        "vad": {
          "valence": 0.52,
          "arousal": 0.48,
          "dominance": 0.61
        }
      }
    ],
    "dominant_topic": "privacy_concerns",
    "countries": {
      "EU": 0.41,
      "US": 0.29,
      "unknown": 0.30
    },
    "languages": {
      "en": 0.48,
      "de": 0.35,
      "fr": 0.17
    },
    "trust_level": 0.35,
    "mood": {
      "positive": 0.12,
      "neutral": 0.31,
      "negative": 0.57
    }
  },
  {
    "id": "insight-004",
    "topics": [
      {
        "topic_id": "topic-004a",
        "topic": "customer_service_issues",
        "weight": 0.38,
        "target": "Apple support",
        "categories": ["Business & Economy", "Customer Service"],
        "keywords": ["long_wait_times", "unhelpful_responses"],
        "emotions": [
          {
            "emotion": "Frustration",
            "intensity": 0.82,
            "cause": "poor_customer_service",
            "description": "Extreme frustration from endless hold times and scripted responses."
          },
          {
            "emotion": "Helplessness",
            "intensity": 0.67,
            "cause": "poor_customer_service",
            "description": "Helplessness when complex issues receive generic solutions."
          }
        ],
        "stance_distribution": {
          "support": 0.05,
          "oppose": 0.85,
          "neutral": 0.08,
          "indifferent": 0.02
        },
        "polarization_degree": 0.91,
        "conflict_intensity": 0.87,
        "communication_style": {
          "aggressive": 0.62,
          "ironic": 0.18,
          "constructive": 0.12,
          "passive": 0.08,
          "positive": 0
        },
        "bipolar_structure": false,
        "vad": {
          "valence": 0.22,
          "arousal": 0.79,
          "dominance": 0.31
        }
      }
    ],
    "dominant_topic": "customer_service_issues",
    "countries": {
      "US": 0.38,
      "IN": 0.25,
      "unknown": 0.37
    },
    "languages": {
      "en": 0.65,
      "hi": 0.22,
      "pt": 0.13
    },
    "trust_level": 0.28,
    "mood": {
      "positive": 0.08,
      "neutral": 0.22,
      "negative": 0.70
    }
  },
  {
    "id": "insight-005",
    "topics": [
      {
        "topic_id": "topic-005a",
        "topic": "ecosystem_lockin",
        "weight": 0.44,
        "target": "Apple ecosystem",
        "categories": ["Technology & Digital Life", "Business & Economy"],
        "keywords": ["switching_costs", "walled_garden"],
        "emotions": [
          {
            "emotion": "Trapped",
            "intensity": 0.59,
            "cause": "ecosystem_lockin",
            "description": "Feeling trapped by high costs and data transfer difficulties."
          },
          {
            "emotion": "Resignation",
            "intensity": 0.51,
            "cause": "ecosystem_lockin",
            "description": "Resignation to staying despite dissatisfaction due to convenience."
          }
        ],
        "stance_distribution": {
          "support": 0.32,
          "oppose": 0.41,
          "neutral": 0.19,
          "indifferent": 0.08
        },
        "polarization_degree": 0.52,
        "conflict_intensity": 0.47,
        "communication_style": {
          "aggressive": 0.23,
          "ironic": 0.34,
          "constructive": 0.28,
          "passive": 0.15,
          "positive": 0
        },
        "bipolar_structure": true,
        "vad": {
          "valence": 0.48,
          "arousal": 0.39,
          "dominance": 0.52
        }
      }
    ],
    "dominant_topic": "ecosystem_lockin",
    "countries": {
      "US": 0.51,
      "JP": 0.27,
      "unknown": 0.22
    },
    "languages": {
      "en": 0.58,
      "ja": 0.29,
      "ko": 0.13
    },
    "trust_level": 0.54,
    "mood": {
      "positive": 0.35,
      "neutral": 0.42,
      "negative": 0.23
    }
  },
  {
    "id": "insight-006",
    "topics": [
      {
        "topic_id": "topic-006a",
        "topic": "innovation_stagnation",
        "weight": 0.67,
        "target": "Apple R&D",
        "categories": ["Technology & Digital Life"],
        "keywords": ["incremental_updates", "lack_of_revolution"],
        "emotions": [
          {
            "emotion": "Boredom",
            "intensity": 0.58,
            "cause": "innovation_stagnation",
            "description": "Boredom with yearly minor spec bumps rather than breakthroughs."
          },
          {
            "emotion": "Disappointment",
            "intensity": 0.73,
            "cause": "innovation_stagnation",
            "description": "Disappointment that Apple rests on past laurels instead of innovating."
          }
        ],
        "stance_distribution": {
          "support": 0.24,
          "oppose": 0.56,
          "neutral": 0.14,
          "indifferent": 0.06
        },
        "polarization_degree": 0.68,
        "conflict_intensity": 0.62,
        "communication_style": {
          "aggressive": 0.31,
          "ironic": 0.41,
          "constructive": 0.21,
          "passive": 0.07,
          "positive": 0
        },
        "bipolar_structure": true,
        "vad": {
          "valence": 0.46,
          "arousal": 0.52,
          "dominance": 0.49
        }
      }
    ],
    "dominant_topic": "innovation_stagnation",
    "countries": {
      "US": 0.62,
      "CN": 0.21,
      "unknown": 0.17
    },
    "languages": {
      "en": 0.71,
      "zh": 0.19,
      "ru": 0.10
    },
    "trust_level": 0.51,
    "mood": {
      "positive": 0.29,
      "neutral": 0.36,
      "negative": 0.35
    }
  },
  {
    "id": "insight-007",
    "topics": [
      {
        "topic_id": "topic-007a",
        "topic": "repair_rights",
        "weight": 0.55,
        "target": "Apple repair policy",
        "categories": ["Business & Economy", "Consumer Rights"],
        "keywords": ["right_to_repair", "parts_pairing"],
        "emotions": [
          {
            "emotion": "Anger",
            "intensity": 0.84,
            "cause": "anti_repair_policies",
            "description": "Anger at deliberate design choices preventing independent repairs."
          }
        ],
        "stance_distribution": {
          "support": 0.09,
          "oppose": 0.82,
          "neutral": 0.07,
          "indifferent": 0.02
        },
        "polarization_degree": 0.93,
        "conflict_intensity": 0.89,
        "communication_style": {
          "aggressive": 0.57,
          "ironic": 0.23,
          "constructive": 0.14,
          "passive": 0.06,
          "positive": 0
        },
        "bipolar_structure": false,
        "vad": {
          "valence": 0.19,
          "arousal": 0.81,
          "dominance": 0.27
        }
      }
    ],
    "dominant_topic": "repair_rights",
    "countries": {
      "US": 0.47,
      "EU": 0.33,
      "unknown": 0.20
    },
    "languages": {
      "en": 0.52,
      "de": 0.28,
      "it": 0.20
    },
    "trust_level": 0.31,
    "mood": {
      "positive": 0.11,
      "neutral": 0.24,
      "negative": 0.65
    }
  }
]
