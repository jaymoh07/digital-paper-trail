"""
Digital Paper Trail – Phase 1: Browser History Parser
Supports: Chrome (JSON exports), Firefox (CSV exports), and generic CSV
"""

import pandas as pd
import json
import csv
import io
from datetime import datetime
from urllib.parse import urlparse
from collections import Counter


# ── Domain category mapping ────────────────────────────────────────────────
DOMAIN_CATEGORIES = {
    # Social Media
    "facebook.com": "Social Media", "instagram.com": "Social Media",
    "twitter.com": "Social Media", "x.com": "Social Media",
    "tiktok.com": "Social Media", "snapchat.com": "Social Media",
    "linkedin.com": "Professional / Networking", "reddit.com": "Social Media",
    "pinterest.com": "Social Media", "tumblr.com": "Social Media",
    "whatsapp.com": "Messaging", "telegram.org": "Messaging",

    # Search & Productivity
    "google.com": "Search & Productivity", "bing.com": "Search & Productivity",
    "duckduckgo.com": "Search & Productivity", "yahoo.com": "Search & Productivity",
    "gmail.com": "Email & Productivity", "outlook.com": "Email & Productivity",
    "docs.google.com": "Email & Productivity", "drive.google.com": "Email & Productivity",
    "notion.so": "Email & Productivity", "trello.com": "Email & Productivity",

    # News
    "bbc.com": "News & Media", "cnn.com": "News & Media",
    "aljazeera.com": "News & Media", "nation.africa": "News & Media",
    "standardmedia.co.ke": "News & Media", "the-star.co.ke": "News & Media",
    "reuters.com": "News & Media", "nytimes.com": "News & Media",

    # Entertainment
    "youtube.com": "Entertainment", "netflix.com": "Entertainment",
    "spotify.com": "Entertainment", "twitch.tv": "Entertainment",
    "soundcloud.com": "Entertainment", "primevideo.com": "Entertainment",

    # Shopping & Finance
    "amazon.com": "Shopping", "ebay.com": "Shopping",
    "jumia.co.ke": "Shopping", "aliexpress.com": "Shopping",
    "shein.com": "Shopping", "kilimall.co.ke": "Shopping",
    "paypal.com": "Finance & Banking", "mpesa.safaricom.co.ke": "Finance & Banking",
    "equity.co.ke": "Finance & Banking", "kcbgroup.com": "Finance & Banking",
    "binance.com": "Finance & Crypto", "coinbase.com": "Finance & Crypto",

    # Education & Tech
    "coursera.org": "Education", "udemy.com": "Education",
    "khanacademy.org": "Education", "edx.org": "Education",
    "stackoverflow.com": "Technology & Dev", "github.com": "Technology & Dev",
    "medium.com": "Education", "wikipedia.org": "Education",

    # Health
    "webmd.com": "Health", "healthline.com": "Health",
    "mayoclinic.org": "Health", "drugs.com": "Health",

    # Known Trackers & Ad Networks
    "doubleclick.net": "Tracker / Ad Network",
    "googleadservices.com": "Tracker / Ad Network",
    "googlesyndication.com": "Tracker / Ad Network",
    "facebook.net": "Tracker / Ad Network",
    "connect.facebook.net": "Tracker / Ad Network",
    "hotjar.com": "Tracker / Ad Network",
    "mixpanel.com": "Tracker / Analytics",
    "segment.com": "Tracker / Analytics",
    "amplitude.com": "Tracker / Analytics",
    "intercom.io": "Tracker / Analytics",
    "hubspot.com": "Tracker / CRM",
    "criteo.com": "Tracker / Ad Network",
    "taboola.com": "Tracker / Ad Network",
    "outbrain.com": "Tracker / Ad Network",
}

SENSITIVE_CATEGORIES = {
    "Health", "Finance & Banking", "Finance & Crypto",
    "Tracker / Ad Network", "Tracker / Analytics"
}
TRACKER_CATEGORIES = {
    "Tracker / Ad Network", "Tracker / Analytics", "Tracker / CRM"
}


def extract_domain(url: str) -> str:
    try:
        parsed = urlparse(url if url.startswith("http") else "https://" + url)
        hostname = parsed.hostname or ""
        return hostname.replace("www.", "")
    except Exception:
        return ""


def categorize_domain(domain: str) -> str:
    if not domain:
        return "Uncategorized"
    if domain in DOMAIN_CATEGORIES:
        return DOMAIN_CATEGORIES[domain]
    parts = domain.split(".")
    for i in range(len(parts)):
        candidate = ".".join(parts[i:])
        if candidate in DOMAIN_CATEGORIES:
            return DOMAIN_CATEGORIES[candidate]
    return "Uncategorized"


def parse_chrome_json(content: str) -> pd.DataFrame:
    data = json.loads(content)
    entries = data.get("Browser History", data if isinstance(data, list) else [])
    rows = []
    for entry in entries:
        url = entry.get("url", "")
        title = entry.get("title", "")
        time_usec = entry.get("time_usec", 0)
        if time_usec:
            try:
                ts = datetime(1601, 1, 1) + pd.Timedelta(microseconds=int(time_usec))
            except Exception:
                ts = None
        else:
            ts = None
        rows.append({"url": url, "title": title, "timestamp": ts})
    return pd.DataFrame(rows)


def parse_firefox_csv(content: str) -> pd.DataFrame:
    reader = csv.DictReader(io.StringIO(content))
    rows = []
    for row in reader:
        url = row.get("URL") or row.get("url") or ""
        title = row.get("Title") or row.get("title") or ""
        visit_count = int(row.get("Visit Count") or row.get("visit_count") or 1)
        last_visit = row.get("Last Visit Date") or row.get("last_visit_date") or ""
        try:
            ts = pd.to_datetime(last_visit, errors="coerce")
        except Exception:
            ts = None
        for _ in range(min(visit_count, 10)):
            rows.append({"url": url, "title": title, "timestamp": ts})
    return pd.DataFrame(rows)


def parse_generic_csv(content: str) -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(content))
    df.columns = [c.lower().strip() for c in df.columns]
    if "url" not in df.columns:
        raise ValueError("CSV must contain a 'url' column.")
    time_col = next((c for c in df.columns if "time" in c or "date" in c), None)
    result = pd.DataFrame()
    result["url"] = df["url"].fillna("")
    result["title"] = df["title"].fillna("") if "title" in df.columns else ""
    result["timestamp"] = pd.to_datetime(df[time_col], errors="coerce") if time_col else None
    return result


def detect_format(filename: str, content: str) -> str:
    fname = filename.lower()
    if fname.endswith(".json"):
        return "chrome_json"
    if fname.endswith(".csv"):
        first_line = content.split("\n")[0].lower()
        if "visit count" in first_line or "last visit" in first_line:
            return "firefox_csv"
        return "generic_csv"
    try:
        json.loads(content[:200])
        return "chrome_json"
    except Exception:
        return "generic_csv"


def parse_history(filename: str, content: str) -> dict:
    fmt = detect_format(filename, content)

    if fmt == "chrome_json":
        df = parse_chrome_json(content)
    elif fmt == "firefox_csv":
        df = parse_firefox_csv(content)
    else:
        df = parse_generic_csv(content)

    if df.empty:
        return {"error": "No entries found in the uploaded file."}

    df["domain"] = df["url"].apply(extract_domain)
    df["category"] = df["domain"].apply(categorize_domain)
    df = df[df["domain"] != ""]

    total_visits = len(df)
    unique_domains = df["domain"].nunique()
    top_domains = df["domain"].value_counts().head(10).to_dict()
    category_counts = df["category"].value_counts().to_dict()

    tracker_visits = df[df["category"].isin(TRACKER_CATEGORIES)]
    sensitive_visits = df[df["category"].isin(SENSITIVE_CATEGORIES)]

    df_time = df.dropna(subset=["timestamp"])
    hourly = {}
    daily = {}
    if not df_time.empty:
        df_time = df_time.copy()
        df_time["hour"] = df_time["timestamp"].dt.hour
        df_time["dayofweek"] = df_time["timestamp"].dt.day_name()
        hourly = df_time["hour"].value_counts().sort_index().to_dict()
        daily = df_time["dayofweek"].value_counts().to_dict()

    records = df[["url", "title", "domain", "category"]].head(100).to_dict(orient="records")

    return {
        "format_detected": fmt,
        "total_visits": total_visits,
        "unique_domains": unique_domains,
        "top_domains": top_domains,
        "category_counts": category_counts,
        "tracker_count": len(tracker_visits),
        "tracker_domains": tracker_visits["domain"].unique().tolist()[:20],
        "sensitive_count": len(sensitive_visits),
        "sensitive_categories": sensitive_visits["category"].value_counts().to_dict(),
        "hourly_activity": {str(k): v for k, v in hourly.items()},
        "daily_activity": daily,
        "records": records,
    }