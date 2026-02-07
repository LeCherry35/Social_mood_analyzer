import uuid
import random
from datetime import datetime, timedelta
from pymongo import MongoClient

MONGODB_URI = "mongodb://root:imnotthepassword@localhost:27017/social_mood_analyzer?authSource=admin"
DB_NAME = "social_mood_analyzer_2"

TOPIC_CATEGORIES_MAP = {
    "pricing_policy_change": {
        "categories": ["Business & Economy", "Technology & Digital Life"],
        "targets": ["Apple company", "Google", "Microsoft", "Netflix", "Amazon"],
        "emotions": ["Anger", "Disappointment", "Frustration", "Anxiety"]
    },
    "loss_of_trust": {
        "categories": ["Business & Economy", "Social Issues & Culture"],
        "targets": ["Apple management", "Meta", "Twitter/X", "OpenAI"],
        "emotions": ["Disappointment", "Sadness", "Anger", "Disgust"]
    },
    "product_quality_decline": {
        "categories": ["Technology & Digital Life", "Business & Economy"],
        "targets": ["Apple company", "Tesla", "Amazon", "Netflix"],
        "emotions": ["Disappointment", "Frustration", "Anger"]
    },
    "customer_service_issues": {
        "categories": ["Business & Economy"],
        "targets": ["Apple company", "Amazon", "Microsoft", "Meta"],
        "emotions": ["Frustration", "Anger", "Disappointment"]
    },
    "privacy_concerns": {
        "categories": ["Technology & Digital Life", "Social Issues & Culture"],
        "targets": ["Meta", "Google", "Apple company", "OpenAI"],
        "emotions": ["Fear", "Anxiety", "Anger", "Disgust"]
    },
    "feature_removal": {
        "categories": ["Technology & Digital Life"],
        "targets": ["Twitter/X", "Netflix", "Google", "Apple company"],
        "emotions": ["Disappointment", "Frustration", "Anger"]
    },
    "subscription_model_change": {
        "categories": ["Business & Economy", "Entertainment & Media"],
        "targets": ["Netflix", "Apple company", "Microsoft"],
        "emotions": ["Anger", "Frustration", "Disappointment"]
    },
    "data_breach_response": {
        "categories": ["Technology & Digital Life", "Social Issues & Culture"],
        "targets": ["Meta", "Twitter/X", "Google"],
        "emotions": ["Fear", "Anxiety", "Anger", "Disgust"]
    },
    "market_competition": {
        "categories": ["Business & Economy"],
        "targets": ["Apple company", "Google", "Microsoft", "Tesla", "Amazon"],
        "emotions": ["Anticipation", "Hope", "Anxiety"]
    },
    "innovation_stagnation": {
        "categories": ["Technology & Digital Life", "Business & Economy"],
        "targets": ["Apple company", "Tesla", "OpenAI"],
        "emotions": ["Disappointment", "Frustration", "Sadness"]
    },
    "user_interface_redesign": {
        "categories": ["Technology & Digital Life"],
        "targets": ["Twitter/X", "Google", "Meta", "Apple company"],
        "emotions": ["Frustration", "Anger", "Disappointment", "Surprise"]
    },
    "platform_censorship": {
        "categories": ["Politics & Governance", "Social Issues & Culture"],
        "targets": ["Twitter/X", "Meta", "Google"],
        "emotions": ["Anger", "Disgust", "Fear"]
    }
}

EMOTION_CAUSE_MAP = {
    "Anger": ["change_of_company_policy", "price_increase", "broken_promises", "poor_communication", "misleading_marketing"],
    "Disappointment": ["broken_promises", "product_defect", "feature_limitation", "lack_of_transparency"],
    "Frustration": ["customer_support_failure", "poor_communication", "product_defect", "feature_limitation"],
    "Fear": ["security_breach", "privacy_violation", "data_misuse"],
    "Anxiety": ["security_breach", "lack_of_transparency", "uncertain_future"],
    "Sadness": ["broken_promises", "loss_of_service", "community_decline"],
    "Joy": ["positive_change", "problem_resolution", "feature_improvement"],
    "Hope": ["promised_improvement", "positive_announcement", "community_support"],
    "Surprise": ["unexpected_change", "sudden_announcement"],
    "Disgust": ["unethical_behavior", "misleading_marketing", "exploitation"],
    "Trust": ["transparent_communication", "consistent_delivery", "ethical_behavior"],
    "Anticipation": ["upcoming_release", "promised_improvement", "market_shift"]
}

EMOTION_DESCRIPTIONS = {
    "Anger": [
        "Users express strong anger due to perceived unfair treatment.",
        "Intense anger emerges from broken trust and unmet expectations.",
        "Anger is directed at company decisions that negatively impact users."
    ],
    "Disappointment": [
        "Users feel disappointed by the failure to meet expectations.",
        "Disappointment stems from undelivered promises and declining quality.",
        "Strong disappointment is expressed regarding recent changes."
    ],
    "Frustration": [
        "Users express frustration with ongoing unresolved issues.",
        "Frustration builds from repeated failures and poor communication.",
        "High frustration levels are evident in user feedback."
    ],
    "Fear": [
        "Users express fear about security and privacy implications.",
        "Fear emerges from uncertainty about data protection.",
        "Concerns about safety create widespread fear."
    ],
    "Anxiety": [
        "Users show anxiety about future changes and their impact.",
        "Anxiety stems from lack of clarity and transparency.",
        "Uncertainty creates heightened anxiety among users."
    ],
    "Sadness": [
        "Users express sadness over the loss of valued features.",
        "Sadness is evident in responses to negative changes.",
        "Deep sadness emerges from broken community bonds."
    ],
    "Joy": [
        "Users express joy about positive developments.",
        "Joy is evident in responses to welcomed improvements.",
        "Strong positive emotions emerge from successful changes."
    ],
    "Hope": [
        "Users express hope for future improvements.",
        "Hope emerges from positive signals and announcements.",
        "Cautious optimism and hope are present in discussions."
    ],
    "Surprise": [
        "Users express surprise at unexpected changes.",
        "Surprise is evident in reactions to sudden announcements.",
        "Unexpected developments create widespread surprise."
    ],
    "Disgust": [
        "Users express disgust at perceived unethical behavior.",
        "Disgust emerges from exploitative practices.",
        "Strong disgust is directed at company actions."
    ],
    "Trust": [
        "Users express trust in transparent communication.",
        "Trust builds from consistent and ethical behavior.",
        "Positive trust signals emerge from reliable actions."
    ],
    "Anticipation": [
        "Users express anticipation for upcoming changes.",
        "Anticipation builds around promised improvements.",
        "Excitement and anticipation are evident in discussions."
    ]
}

KEYWORDS_POOL = [
    "subscription", "pricing", "privacy", "security", "quality", "support",
    "update", "feature", "bug", "performance", "design", "policy", "trust",
    "value", "competition", "alternative", "boycott", "complaint"
]

KEYWORDS_POOL = [
    "subscription", "pricing", "privacy", "security", "quality", "support",
    "update", "feature", "bug", "performance", "design", "policy", "trust",
    "value", "competition", "alternative", "boycott", "complaint"
]

COUNTRIES_POOL = ["US", "UK", "DE", "FR", "CA", "AU", "JP", "IN", "BR", "unknown"]
LANGUAGES_POOL = ["en", "de", "fr", "es", "pt", "ja", "zh", "ru", "uk", "it"]

def generate_time_gap():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=random.randint(7, 30))
    return f"{start_date.strftime('%Y-%m-%d')}..{end_date.strftime('%Y-%m-%d')}"

def generate_request():
    requests = [
        "Analyze customer sentiment about recent pricing changes",
        "Monitor public opinion on new product launch",
        "Track brand reputation after policy announcement",
        "Evaluate user reactions to service updates",
        "Assess competitive positioning in market",
        "Measure customer satisfaction trends",
        "Identify emerging issues and concerns",
        "Analyze feedback on customer support quality"
    ]
    return random.choice(requests)

def generate_emotion(allowed_emotions=None):
    if allowed_emotions:
        emotion = random.choice(allowed_emotions)
    else:
        emotion = random.choice(list(EMOTION_CAUSE_MAP.keys()))
    
    intensity = round(random.uniform(0.3, 0.95), 2)
    
    if intensity >= 0.7:
        intensity_term = "strong"
    elif intensity >= 0.5:
        intensity_term = "moderate"
    else:
        intensity_term = "mild"
    
    cause = random.choice(EMOTION_CAUSE_MAP[emotion])
    description = random.choice(EMOTION_DESCRIPTIONS[emotion])
    
    return {
        "emotion": emotion,
        "intensity": intensity,
        "cause": cause,
        "description": description
    }

def generate_stance_distribution():
    values = [random.uniform(0.05, 0.50) for _ in range(4)]
    total = sum(values)
    
    support = round(values[0] / total, 2)
    oppose = round(values[1] / total, 2)
    neutral = round(values[2] / total, 2)
    indifferent = max(0.0, round(1.0 - support - oppose - neutral, 2))
    
    actual_total = support + oppose + neutral + indifferent
    if actual_total != 1.0:
        diff = 1.0 - actual_total
        oppose = max(0.0, round(oppose + diff, 2))
    
    return {
        "support": support,
        "oppose": oppose,
        "neutral": neutral,
        "indifferent": indifferent
    }

def generate_communication_style():
    values = [random.uniform(0.05, 0.40) for _ in range(5)]
    total = sum(values)
    
    aggressive = round(values[0] / total, 2)
    ironic = round(values[1] / total, 2)
    constructive = round(values[2] / total, 2)
    passive = round(values[3] / total, 2)
    positive = max(0.0, round(1.0 - aggressive - ironic - constructive - passive, 2))
    
    actual_total = aggressive + ironic + constructive + passive + positive
    if actual_total != 1.0:
        diff = 1.0 - actual_total
        constructive = max(0.0, round(constructive + diff, 2))
    
    return {
        "aggressive": aggressive,
        "ironic": ironic,
        "constructive": constructive,
        "passive": passive,
        "positive": positive
    }

def generate_vad():
    return {
        "valence": round(random.uniform(0.2, 0.8), 2),
        "arousal": round(random.uniform(0.2, 0.8), 2),
        "dominance": round(random.uniform(0.3, 0.7), 2)
    }

def generate_topic():
    topic_id = str(uuid.uuid4())
    topic_name = random.choice(list(TOPIC_CATEGORIES_MAP.keys()))
    topic_config = TOPIC_CATEGORIES_MAP[topic_name]
    
    target = random.choice(topic_config["targets"])
    categories = topic_config["categories"][:random.randint(1, len(topic_config["categories"]))]
    
    num_emotions = random.randint(2, 4)
    emotions = [generate_emotion(topic_config["emotions"]) for _ in range(num_emotions)]
    
    num_keywords = random.randint(3, 6)
    keywords = random.sample(KEYWORDS_POOL, num_keywords)
    
    return {
        "topic_id": topic_id,
        "topic": topic_name,
        "weight": round(random.uniform(0.15, 0.60), 2),
        "target": target,
        "categories": categories,
        "keywords": keywords,
        "emotions": emotions,
        "stance_distribution": generate_stance_distribution(),
        "polarization_degree": round(random.uniform(0.3, 0.85), 2),
        "conflict_intensity": round(random.uniform(0.2, 0.80), 2),
        "communication_style": generate_communication_style(),
        "bipolar_structure": random.choice([True, False]),
        "vad": generate_vad()
    }

def generate_countries():
    num_countries = random.randint(1, 4)
    countries = {}
    
    if random.random() > 0.3:
        selected = random.sample([c for c in COUNTRIES_POOL if c != "unknown"], num_countries)
        weights = [random.uniform(0.1, 0.5) for _ in selected]
        total = sum(weights)
        
        for country, weight in zip(selected, weights):
            countries[country] = round(weight / total * random.uniform(0.4, 0.8), 2)
        
        countries["unknown"] = round(1 - sum(countries.values()), 2)
    else:
        countries["unknown"] = 1.0
    
    return countries

def generate_languages():
    if random.random() < 0.15:
        return {random.choice(LANGUAGES_POOL): 1.0}
    
    num_languages = random.randint(2, 3)
    languages = {}
    
    selected = random.sample(LANGUAGES_POOL, num_languages)
    weights = [random.uniform(0.2, 0.6) for _ in selected]
    total = sum(weights)
    
    for lang, weight in zip(selected, weights):
        languages[lang] = round(weight / total, 2)
    
    total_weight = sum(languages.values())
    if total_weight != 1.0:
        first_lang = list(languages.keys())[0]
        languages[first_lang] = round(languages[first_lang] + (1.0 - total_weight), 2)
    
    return languages

def generate_mood():
    values = [random.uniform(0.15, 0.50) for _ in range(3)]
    total = sum(values)
    
    positive = round(values[0] / total, 2)
    neutral = round(values[1] / total, 2)
    negative = max(0.0, round(1.0 - positive - neutral, 2))
    
    actual_total = positive + neutral + negative
    if actual_total != 1.0:
        diff = 1.0 - actual_total
        neutral = max(0.0, round(neutral + diff, 2))
    
    return {
        "positive": positive,
        "neutral": neutral,
        "negative": negative
    }

def generate_source_record():
    record_id = str(uuid.uuid4())
    
    return {
        "id": record_id,
        "source": "youtube",
        "link": f"https://www.youtube.com/watch?v={uuid.uuid4().hex[:11]}",
        "time_gap": generate_time_gap(),
        "request": generate_request(),
        "metadata": {},
        "content": {}
    }

def generate_analytics_record(source_id):
    num_topics = random.randint(2, 4)
    topics = [generate_topic() for _ in range(num_topics)]
    
    topics_sorted = sorted(topics, key=lambda x: x["weight"], reverse=True)
    total_weight = sum(t["weight"] for t in topics_sorted)
    for topic in topics_sorted:
        topic["weight"] = round(topic["weight"] / total_weight, 2)
    
    weight_diff = 1.0 - sum(t["weight"] for t in topics_sorted)
    if weight_diff != 0:
        topics_sorted[0]["weight"] = round(topics_sorted[0]["weight"] + weight_diff, 2)
    
    return {
        "id": source_id,
        "topics": topics_sorted,
        "dominant_topic": topics_sorted[0]["topic"],
        "countries": generate_countries(),
        "languages": generate_languages(),
        "trust_level": round(random.uniform(0.3, 0.85), 2),
        "mood": generate_mood()
    }

def seed_database(num_records=10):
    client = MongoClient(MONGODB_URI)
    db = client[DB_NAME]
    
    sources_collection = db["sources"]
    analytics_collection = db["analytics"]
    
    sources_collection.delete_many({})
    analytics_collection.delete_many({})
    
    print(f"Generating {num_records} mock records...")
    
    for i in range(num_records):
        source = generate_source_record()
        analytics = generate_analytics_record(source["id"])
        
        sources_collection.insert_one(source)
        analytics_collection.insert_one(analytics)
        
        print(f"  [{i+1}/{num_records}] Created source {source['id'][:8]}... with {len(analytics['topics'])} topics")
    
    print(f"\n✓ Successfully seeded database with {num_records} records")
    print(f"  - Sources collection: {sources_collection.count_documents({})} documents")
    print(f"  - Analytics collection: {analytics_collection.count_documents({})} documents")
    
    client.close()

if __name__ == "__main__":
    import sys
    
    num_records = 10
    if len(sys.argv) > 1:
        try:
            num_records = int(sys.argv[1])
        except ValueError:
            print("Usage: python seed_mock_data.py [number_of_records]")
            sys.exit(1)
    
    print(f"Seeding MongoDB at {MONGODB_URI}")
    print(f"Database: {DB_NAME}")
    print(f"Number of records: {num_records}\n")
    
    seed_database(num_records)
