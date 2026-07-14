"""
RegAI Foresight — Real-Time Regulatory Signal Ingestion
========================================================
Collects press releases / news from official regulatory sources (RSS)
and caches them locally (SQLite). Feeds the momentum scorer.

Drop-in location : regai_foresight/data/ingestion.py
Dependency       : pip install feedparser
Test             : python -m regai_foresight.data.ingestion

Author: Mouhab Douzi — RegAI Foresight, Talan Tunisie 2026
"""

from __future__ import annotations

import os
import re
import sqlite3
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

try:
    import feedparser  # pip install feedparser
except ImportError:  # graceful degradation — scorer falls back to static scores
    feedparser = None

# ---------------------------------------------------------------------------
# Sources — authority weight reflects how strongly a signal from this body
# indicates forthcoming regulation. URLs are editable; dead feeds are skipped
# silently and reported in the refresh report.
# ---------------------------------------------------------------------------
SOURCES: Dict[str, Dict] = {
    "BIS":  {"url": "https://www.bis.org/list/press_releases/index.rss", "weight": 1.00},
    "BCBS": {"url": "https://www.bis.org/list/bcbs/index.rss",           "weight": 1.00},
    "EBA":  {"url": "https://www.eba.europa.eu/rss.xml",                 "weight": 0.95},
    "ESMA": {"url": "https://www.esma.europa.eu/rss.xml",                "weight": 0.85},
    "FSB":  {"url": "https://www.fsb.org/feed/",                         "weight": 0.90},
    "ECB":  {"url": "https://www.ecb.europa.eu/rss/press.html",          "weight": 0.90},
}

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "feed_cache.db")
LOOKBACK_DAYS = 90          # momentum window
FETCH_TIMEOUT = 12          # seconds per feed


@dataclass
class Article:
    source: str
    title: str
    summary: str
    link: str
    published: datetime
    weight: float

    @property
    def text(self) -> str:
        return f"{self.title} {self.summary}".lower()


# ---------------------------------------------------------------------------
# SQLite cache
# ---------------------------------------------------------------------------
def _conn() -> sqlite3.Connection:
    c = sqlite3.connect(DB_PATH)
    c.execute(
        """CREATE TABLE IF NOT EXISTS articles (
               link TEXT PRIMARY KEY, source TEXT, title TEXT,
               summary TEXT, published REAL, weight REAL)"""
    )
    return c


def _clean(html: str) -> str:
    return re.sub(r"<[^>]+>", " ", html or "")[:1500]


def fetch_all(verbose: bool = False) -> Dict:
    """Fetch every configured feed, upsert into cache. Returns a report dict."""
    report = {"fetched_at": datetime.now(timezone.utc).isoformat(),
              "sources_ok": [], "sources_failed": [], "new_articles": 0}
    if feedparser is None:
        report["sources_failed"] = list(SOURCES)
        report["error"] = "feedparser not installed — run: pip install feedparser"
        return report

    con = _conn()
    for name, cfg in SOURCES.items():
        try:
            feed = feedparser.parse(cfg["url"])
            if feed.bozo and not feed.entries:
                raise ValueError(str(feed.bozo_exception)[:80])
            for e in feed.entries[:60]:
                ts = e.get("published_parsed") or e.get("updated_parsed")
                published = (datetime.fromtimestamp(time.mktime(ts), tz=timezone.utc)
                             if ts else datetime.now(timezone.utc))
                cur = con.execute(
                    "INSERT OR IGNORE INTO articles VALUES (?,?,?,?,?,?)",
                    (e.get("link", ""), name, _clean(e.get("title", "")),
                     _clean(e.get("summary", "")), published.timestamp(), cfg["weight"]))
                report["new_articles"] += cur.rowcount
            report["sources_ok"].append(name)
            if verbose:
                print(f"  [OK]   {name}: {len(feed.entries)} entries")
        except Exception as exc:  # network error / dead feed → skip, keep demo alive
            report["sources_failed"].append(name)
            if verbose:
                print(f"  [SKIP] {name}: {exc}")
    con.commit()
    con.close()
    return report


def recent_articles(days: int = LOOKBACK_DAYS) -> List[Article]:
    """Return cached articles within the lookback window (works offline)."""
    if not os.path.exists(DB_PATH):
        return []
    floor = (datetime.now(timezone.utc) - timedelta(days=days)).timestamp()
    con = _conn()
    rows = con.execute(
        "SELECT source,title,summary,link,published,weight FROM articles "
        "WHERE published >= ? ORDER BY published DESC", (floor,)).fetchall()
    con.close()
    return [Article(s, t, sm, l, datetime.fromtimestamp(p, tz=timezone.utc), w)
            for s, t, sm, l, p, w in rows]


def cache_stats() -> Dict:
    arts = recent_articles()
    return {"db_path": DB_PATH, "articles_in_window": len(arts),
            "window_days": LOOKBACK_DAYS,
            "by_source": {s: sum(1 for a in arts if a.source == s) for s in SOURCES}}


if __name__ == "__main__":
    print("RegAI Foresight — ingestion test")
    rep = fetch_all(verbose=True)
    print(f"\nNew articles cached : {rep['new_articles']}")
    print(f"Sources OK          : {', '.join(rep['sources_ok']) or 'none'}")
    print(f"Sources failed      : {', '.join(rep['sources_failed']) or 'none'}")
    print(f"Window stats        : {cache_stats()}")
