import feedparser
import requests
from bs4 import BeautifulSoup
from cachetools import TTLCache
from typing import List, Dict, Any

ARTICLE_CACHE = TTLCache(maxsize=500, ttl=60 * 30)


def normalize(s: str) -> str:
    return (s or "").lower().strip()


def matched_keywords(text: str, keywords: List[str]) -> List[str]:
    t = normalize(text)
    hits = []
    for k in keywords:
        kk = normalize(k)
        if kk and kk in t:
            hits.append(k)
    return hits


def parse_feed(feed_url: str) -> List[Dict[str, Any]]:
    f = feedparser.parse(feed_url)

    items = []
    for e in getattr(f, "entries", []):
        title = getattr(e, "title", "") or ""
        link = getattr(e, "link", "") or ""
        published = getattr(e, "published", "") or getattr(e, "updated", "") or ""

        items.append({
            "title": title,
            "link": link,
            "published": published,
            "source_feed": feed_url,
        })

    return items


def fetch_article_text(url: str, timeout: int = 8) -> str:
    if url in ARTICLE_CACHE:
        return ARTICLE_CACHE[url]
    
    print("fetching:", url)
    try:
        r = requests.get(
            url,
            timeout=timeout,
            headers={
                "User-Agent": "Mozilla/5.0 (KeywordNewsBot)"
            },
        )
        r.raise_for_status()

        soup = BeautifulSoup(r.text, "html.parser")

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        article = soup.find("article")
        text = article.get_text(" ", strip=True) if article else soup.get_text(" ", strip=True)

        text = text[:200_000]
        ARTICLE_CACHE[url] = text
        return text

    except Exception:
        return ""
