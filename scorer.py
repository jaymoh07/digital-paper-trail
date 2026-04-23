# scorer.py — Privacy Score Calculator

WEIGHTS = {
    "tracker_ratio": 30,      # % of visits that are trackers (max 30 pts)
    "sensitive_ratio": 25,    # % of visits to sensitive categories (max 25 pts)
    "unique_trackers": 20,    # how many unique tracker domains (max 20 pts)
    "social_exposure": 15,    # social media visit ratio (max 15 pts)
    "data_broker_hits": 10,   # known data broker domains (max 10 pts)
}

DATA_BROKER_DOMAINS = {
    "acxiom.com", "experian.com", "equifax.com",
    "transunion.com", "spokeo.com", "whitepages.com",
    "intelius.com", "mylife.com", "beenverified.com"
}

SENSITIVE_CATS = {
    "Health", "Finance & Banking", "Finance & Crypto",
    "Tracker / Ad Network", "Tracker / Analytics"
}
TRACKER_CATS = {
    "Tracker / Ad Network", "Tracker / Analytics", "Tracker / CRM"
}
SOCIAL_CATS = {"Social Media", "Messaging"}


def calculate_score(parsed_data: dict) -> dict:
    total = parsed_data.get("total_visits", 1) or 1
    cats = parsed_data.get("category_counts", {})
    top_domains = parsed_data.get("top_domains", {})

    tracker_visits = sum(v for k, v in cats.items() if k in TRACKER_CATS)
    sensitive_visits = sum(v for k, v in cats.items() if k in SENSITIVE_CATS)
    social_visits = sum(v for k, v in cats.items() if k in SOCIAL_CATS)
    unique_trackers = len(parsed_data.get("tracker_domains", []))
    broker_hits = sum(1 for d in top_domains if d in DATA_BROKER_DOMAINS)

    scores = {
        "tracker_ratio": min((tracker_visits / total) * 200, 30),
        "sensitive_ratio": min((sensitive_visits / total) * 150, 25),
        "unique_trackers": min(unique_trackers * 2, 20),
        "social_exposure": min((social_visits / total) * 100, 15),
        "data_broker_hits": min(broker_hits * 3, 10),
    }

    total_score = round(sum(scores.values()))

    if total_score >= 70:
        risk = "High Risk"
    elif total_score >= 40:
        risk = "Medium Risk"
    else:
        risk = "Low Risk"

    return {
        "score": total_score,
        "risk_level": risk,
        "breakdown": scores,
        "summary": generate_summary(total_score, scores)
    }


def generate_summary(score, breakdown):
    lines = []
    if breakdown["tracker_ratio"] > 15:
        lines.append("A significant portion of your browsing is captured by ad trackers.")
    if breakdown["sensitive_ratio"] > 12:
        lines.append("You frequently visit sensitive categories like health or finance sites.")
    if breakdown["unique_trackers"] > 10:
        lines.append("You are being followed by a large number of unique tracker domains.")
    if not lines:
        lines.append("Your privacy exposure appears relatively low based on this history.")
    return " ".join(lines)