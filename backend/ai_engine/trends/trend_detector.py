"""
Trend detector — scrapes Google Trends, Reddit, and DuckDuckGo
to surface high-relevance content topics for Primacy Infotech.
"""
import json
import httpx
from typing import List
from openai import OpenAI

from core.config import settings
from ai_engine.prompts.templates import TREND_ANALYSIS_PROMPT

INDUSTRY_KEYWORDS = [
    "AI marketing",
    "digital marketing India",
    "SEO trends",
    "social media strategy",
    "web development",
    "software development",
    "IT services",
    "content marketing",
    "generative AI business",
    "automation tools",
]


def scrape_google_trends() -> List[dict]:
    """Fetch trending search topics from Google Trends via pytrends."""
    try:
        from pytrends.request import TrendReq
        pt = TrendReq(hl="en-IN", tz=330, timeout=(10, 25))
        pt.build_payload(kw_list=INDUSTRY_KEYWORDS[:5], geo="IN", timeframe="now 7-d")
        related = pt.related_queries()

        topics = []
        for kw, data in related.items():
            if data and data.get("top") is not None:
                for _, row in data["top"].head(3).iterrows():
                    topics.append({"topic": row["query"], "score": float(row["value"]) / 100, "source": "google_trends"})
        return topics
    except Exception as e:
        print(f"[TRENDS] Google Trends error: {e}")
        return []


def scrape_reddit_trending() -> List[dict]:
    """Fetch trending posts from relevant subreddits."""
    subreddits = ["digital_marketing", "SEO", "marketing", "artificial", "webdev"]
    topics = []

    try:
        import praw
        reddit = praw.Reddit(
            client_id=settings.REDDIT_CLIENT_ID,
            client_secret=settings.REDDIT_CLIENT_SECRET,
            user_agent=settings.REDDIT_USER_AGENT,
        )
        for sub in subreddits:
            for post in reddit.subreddit(sub).hot(limit=5):
                topics.append({
                    "topic": post.title,
                    "score": min(post.score / 1000, 1.0),
                    "source": "reddit",
                })
    except Exception as e:
        print(f"[TRENDS] Reddit error: {e}")

    return topics


def scrape_duckduckgo_trending() -> List[dict]:
    """Use DuckDuckGo instant answers as lightweight trending fallback."""
    topics = []
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            for kw in INDUSTRY_KEYWORDS[:3]:
                results = list(ddgs.news(kw, region="in-en", safesearch="off", max_results=3))
                for r in results:
                    topics.append({"topic": r.get("title", ""), "score": 0.5, "source": "news"})
    except Exception as e:
        print(f"[TRENDS] DuckDuckGo error: {e}")
    return topics


def ai_refine_topics(raw_topics: List[dict], brand_profile: str) -> List[dict]:
    """
    Use GPT-4o to score and refine raw trending topics
    for relevance to Primacy Infotech's services.
    """
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    raw_str = "\n".join([f"- {t['topic']} (score: {t['score']:.2f}, source: {t['source']})" for t in raw_topics[:30]])

    prompt = TREND_ANALYSIS_PROMPT.format(
        raw_trends=raw_str,
        company_profile=brand_profile,
    )

    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.5,
    )

    try:
        data = json.loads(response.choices[0].message.content)
        if isinstance(data, list):
            return data
        # Handle wrapped response
        for v in data.values():
            if isinstance(v, list):
                return v
    except Exception as e:
        print(f"[TRENDS] AI refinement parse error: {e}")

    return []


def detect_trends(brand_profile: str = "") -> List[dict]:
    """Main entry — aggregates from all sources and AI-refines."""
    all_raw = []
    all_raw.extend(scrape_google_trends())
    all_raw.extend(scrape_reddit_trending())
    all_raw.extend(scrape_duckduckgo_trending())

    if not all_raw:
        # Fallback: static seeds
        all_raw = [{"topic": kw, "score": 0.6, "source": "static"} for kw in INDUSTRY_KEYWORDS]

    refined = ai_refine_topics(all_raw, brand_profile)
    return refined
