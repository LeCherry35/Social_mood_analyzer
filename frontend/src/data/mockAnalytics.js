// Mock analytics data for dashboard
export const mockAnalyticsData = [
  {
    id: "550e8400-e29b-41d4-a716-446655440001",
    source: "YouTube Video: Apple iPhone 15 Launch",
    timestamp: "2024-01-15T10:30:00Z",
    topics: [
      {
        topic_id: "topic-001",
        topic: "pricing_policy_change",
        weight: 0.46,
        target: "Apple company",
        categories: ["Business & Economy", "Technology & Digital Life"],
        keywords: ["price", "expensive", "cost", "affordability", "budget"],
        emotions: [
          {
            emotion: "Anger",
            intensity: 0.78,
            cause: "change_of_company_policy",
            description: "Users are frustrated with the significant price increase compared to previous models."
          },
          {
            emotion: "Disappointment",
            intensity: 0.62,
            cause: "change_of_company_policy",
            description: "Customers feel let down by the company's decision to raise prices without added value."
          }
        ],
        stance_distribution: {
          support: 0.18,
          oppose: 0.61,
          neutral: 0.12,
          indifferent: 0.09
        },
        polarization_degree: 0.74,
        conflict_intensity: 0.69,
        communication_style: {
          aggressive: 0.41,
          ironic: 0.22,
          constructive: 0.19,
          passive: 0.18,
          positive: 0
        },
        bipolar_structure: true,
        vad: {
          valence: 0.37,
          arousal: 0.78,
          dominance: 0.55
        }
      },
      {
        topic_id: "topic-002",
        topic: "loss_of_trust",
        weight: 0.29,
        target: "Apple management",
        categories: ["Business & Economy"],
        keywords: ["trust", "credibility", "loyalty", "disappointment"],
        emotions: [
          {
            emotion: "Distrust",
            intensity: 0.71,
            cause: "corporate_decisions",
            description: "Long-time customers express loss of faith in Apple's commitment to users."
          },
          {
            emotion: "Sadness",
            intensity: 0.55,
            cause: "brand_relationship_change",
            description: "Users mourn the perceived shift in Apple's values and priorities."
          }
        ],
        stance_distribution: {
          support: 0.15,
          oppose: 0.68,
          neutral: 0.10,
          indifferent: 0.07
        },
        polarization_degree: 0.82,
        conflict_intensity: 0.65,
        communication_style: {
          aggressive: 0.28,
          ironic: 0.31,
          constructive: 0.22,
          passive: 0.19,
          positive: 0
        },
        bipolar_structure: true,
        vad: {
          valence: 0.28,
          arousal: 0.62,
          dominance: 0.41
        }
      }
    ],
    dominant_topic: "pricing_policy_change",
    countries: {
      US: 0.32,
      UK: 0.15,
      DE: 0.12,
      unknown: 0.41
    },
    languages: {
      en: 0.54,
      de: 0.31,
      uk: 0.15
    },
    trust_level: 0.33,
    mood: {
      positive: 0.18,
      neutral: 0.34,
      negative: 0.48
    }
  },
  {
    id: "550e8400-e29b-41d4-a716-446655440002",
    source: "News Article: Tesla Autopilot Update",
    timestamp: "2024-01-20T14:15:00Z",
    topics: [
      {
        topic_id: "topic-003",
        topic: "safety_concerns",
        weight: 0.52,
        target: "Tesla Autopilot",
        categories: ["Technology & Digital Life", "Safety & Security"],
        keywords: ["safety", "accident", "autonomous", "risk", "regulation"],
        emotions: [
          {
            emotion: "Fear",
            intensity: 0.69,
            cause: "safety_incidents",
            description: "Users express serious concerns about autopilot safety after recent incidents."
          },
          {
            emotion: "Anxiety",
            intensity: 0.58,
            cause: "technology_reliability",
            description: "Uncertainty about trusting autonomous driving technology in daily use."
          }
        ],
        stance_distribution: {
          support: 0.25,
          oppose: 0.48,
          neutral: 0.18,
          indifferent: 0.09
        },
        polarization_degree: 0.61,
        conflict_intensity: 0.55,
        communication_style: {
          aggressive: 0.18,
          ironic: 0.12,
          constructive: 0.48,
          passive: 0.12,
          positive: 0.10
        },
        bipolar_structure: false,
        vad: {
          valence: 0.42,
          arousal: 0.68,
          dominance: 0.38
        }
      },
      {
        topic_id: "topic-004",
        topic: "innovation_praise",
        weight: 0.31,
        target: "Tesla",
        categories: ["Technology & Digital Life"],
        keywords: ["innovation", "progress", "future", "technology"],
        emotions: [
          {
            emotion: "Excitement",
            intensity: 0.72,
            cause: "technological_advancement",
            description: "Enthusiasts celebrate the cutting-edge features and improvements in the update."
          },
          {
            emotion: "Hope",
            intensity: 0.64,
            cause: "future_potential",
            description: "Optimism about the future of autonomous driving and transportation."
          }
        ],
        stance_distribution: {
          support: 0.68,
          oppose: 0.12,
          neutral: 0.15,
          indifferent: 0.05
        },
        polarization_degree: 0.45,
        conflict_intensity: 0.32,
        communication_style: {
          aggressive: 0.05,
          ironic: 0.08,
          constructive: 0.38,
          passive: 0.12,
          positive: 0.37
        },
        bipolar_structure: false,
        vad: {
          valence: 0.78,
          arousal: 0.71,
          dominance: 0.62
        }
      }
    ],
    dominant_topic: "safety_concerns",
    countries: {
      US: 0.45,
      CA: 0.18,
      GB: 0.12,
      unknown: 0.25
    },
    languages: {
      en: 0.82,
      fr: 0.10,
      es: 0.08
    },
    trust_level: 0.58,
    mood: {
      positive: 0.42,
      neutral: 0.35,
      negative: 0.23
    }
  },
  {
    id: "550e8400-e29b-41d4-a716-446655440003",
    source: "YouTube Video: Microsoft AI Copilot Review",
    timestamp: "2024-01-22T09:45:00Z",
    topics: [
      {
        topic_id: "topic-005",
        topic: "productivity_benefits",
        weight: 0.58,
        target: "Microsoft Copilot",
        categories: ["Technology & Digital Life", "Business & Economy"],
        keywords: ["productivity", "efficiency", "workflow", "AI assistant", "helpful"],
        emotions: [
          {
            emotion: "Satisfaction",
            intensity: 0.74,
            cause: "positive_experience",
            description: "Users report significant time savings and improved work quality with AI assistance."
          },
          {
            emotion: "Joy",
            intensity: 0.61,
            cause: "tool_effectiveness",
            description: "Delight in discovering features that simplify complex tasks."
          }
        ],
        stance_distribution: {
          support: 0.72,
          oppose: 0.08,
          neutral: 0.14,
          indifferent: 0.06
        },
        polarization_degree: 0.28,
        conflict_intensity: 0.15,
        communication_style: {
          aggressive: 0.03,
          ironic: 0.05,
          constructive: 0.58,
          passive: 0.08,
          positive: 0.26
        },
        bipolar_structure: false,
        vad: {
          valence: 0.82,
          arousal: 0.52,
          dominance: 0.71
        }
      }
    ],
    dominant_topic: "productivity_benefits",
    countries: {
      US: 0.38,
      IN: 0.22,
      GB: 0.15,
      unknown: 0.25
    },
    languages: {
      en: 0.91,
      hi: 0.05,
      es: 0.04
    },
    trust_level: 0.78,
    mood: {
      positive: 0.71,
      neutral: 0.22,
      negative: 0.07
    }
  }
];
