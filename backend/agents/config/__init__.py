# GATE Topic Weights Configuration
# Based on GATE 2024 Computer Science exam structure
# Weights reflect relative importance and difficulty of topics

TOPIC_WEIGHTS = {
    "General Aptitude": 0.15,
    "Mathematics": 0.13,
    "Programming & Data Structures": 0.15,
    "Algorithms": 0.10,
    "Operating Systems": 0.10,
    "Computer Networks": 0.09,
    "Computer Organization & Architecture": 0.08,
    "Digital Logic": 0.06,
    "Theory of Computation": 0.06,
    "Miscellaneous": 0.08
}

# Normalize weights to ensure they sum to 1.0
TOTAL_WEIGHT = sum(TOPIC_WEIGHTS.values())
NORMALIZED_WEIGHTS = {topic: weight/TOTAL_WEIGHT for topic, weight in TOPIC_WEIGHTS.items()}

# Helper function to get weight for a topic
def get_topic_weight(topic: str) -> float:
    """
    Get normalized weight for a given topic
    Returns 0.0 if topic not found
    """
    return NORMALIZED_WEIGHTS.get(topic, 0.0)

# Helper function to get all available topics
def get_all_topics() -> list:
    """
    Get list of all available topics
    """
    return list(TOPIC_WEIGHTS.keys())

# Helper function to validate topic weight distribution
def validate_weights():
    """
    Validate that weights sum to 1.0
    """
    total = sum(NORMALIZED_WEIGHTS.values())
    return abs(total - 1.0) < 0.001  # Allow small floating point error
