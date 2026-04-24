# profiler.py — Data Broker Profile Generator (local simulation)

import random

def generate_profile(parsed_data: dict, score_data: dict) -> str:
    cats = parsed_data.get("category_counts", {})
    top_domains = list(parsed_data.get("top_domains", {}).keys())
    total = parsed_data.get("total_visits", 1) or 1
    score = score_data.get("score", 0)

    # ── Infer age range ───────────────────────────────────────────────
    age = "18–24"
    if "Professional / Networking" in cats or "Finance & Banking" in cats:
        age = "25–34"
    if cats.get("Finance & Crypto", 0) > 5:
        age = "20–30"
    if cats.get("News & Media", 0) > cats.get("Entertainment", 0):
        age = "30–45"

    # ── Infer gender signal (based on category patterns) ──────────────
    gender = "likely male"
    if cats.get("Shopping", 0) > cats.get("Technology & Dev", 0) * 2:
        gender = "likely female"

    # ── Infer interests ───────────────────────────────────────────────
    interests = []
    if cats.get("Technology & Dev", 0) > 0:
        interests.append("software development and open-source technology")
    if cats.get("Entertainment", 0) > 10:
        interests.append("video streaming and digital entertainment")
    if cats.get("Education", 0) > 5:
        interests.append("online learning and self-improvement")
    if cats.get("Finance & Crypto", 0) > 0:
        interests.append("cryptocurrency and alternative investments")
    if cats.get("Shopping", 0) > 5:
        interests.append("e-commerce and consumer products")
    if cats.get("Health", 0) > 0:
        interests.append("health, wellness, and medical information")
    if cats.get("News & Media", 0) > 5:
        interests.append("current events and news media")
    if cats.get("Social Media", 0) > 10:
        interests.append("social networking and viral content")
    if not interests:
        interests.append("general web browsing")

    # ── Infer purchase intent ─────────────────────────────────────────
    intent = "low"
    if cats.get("Shopping", 0) > 5:
        intent = "medium"
    if cats.get("Shopping", 0) > 15 or cats.get("Finance & Banking", 0) > 5:
        intent = "high"

    # ── Infer location signal ─────────────────────────────────────────
    location = "Sub-Saharan Africa"
    if "jumia.co.ke" in top_domains or "nation.africa" in top_domains:
        location = "Kenya"
    if "standardmedia.co.ke" in top_domains or "equity.co.ke" in top_domains:
        location = "Nairobi, Kenya"

    # ── Infer political/social signal ────────────────────────────────
    social_signal = ""
    if cats.get("News & Media", 0) > 10:
        social_signal = "Politically engaged. "
    if cats.get("Social Media", 0) > 20:
        social_signal += "High social media dependency — susceptible to targeted political ads. "

    # ── Infer risk flags ──────────────────────────────────────────────
    flags = []
    if cats.get("Health", 0) > 3:
        flags.append("browsing health content suggesting possible medical condition")
    if cats.get("Finance & Crypto", 0) > 3:
        flags.append("active interest in high-risk financial products")
    if parsed_data.get("tracker_count", 0) > 20:
        flags.append("extensively tracked across multiple ad networks")

    # ── Build the profile ─────────────────────────────────────────────
    interest_str = ", ".join(interests[:3])
    flag_str = ("; flagged for " + ", ".join(flags)) if flags else ""

    profile = (
        f"PROFILE #{random.randint(10000,99999)} — CONFIDENCE: {'HIGH' if score > 60 else 'MEDIUM'}. "
        f"Target is {gender}, estimated age {age}, based in {location}. "
        f"Primary interests: {interest_str}. "
        f"Purchase intent: {intent}. "
        f"{social_signal}"
        f"Recommended ad categories: "
        f"{'crypto exchanges, ' if cats.get('Finance & Crypto',0) > 0 else ''}"
        f"{'EdTech platforms, ' if cats.get('Education',0) > 0 else ''}"
        f"{'streaming services, ' if cats.get('Entertainment',0) > 10 else ''}"
        f"{'health supplements, ' if cats.get('Health',0) > 0 else ''}"
        f"{'developer tools, ' if cats.get('Technology & Dev',0) > 0 else ''}"
        f"{'fashion and lifestyle brands' if 'likely female' in gender else 'tech gadgets and software'}. "
        f"Data broker value score: ${random.randint(2,12)}.{random.randint(10,99)}/month{flag_str}."
    )

    return profile