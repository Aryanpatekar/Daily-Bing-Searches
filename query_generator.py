"""
query_generator.py
------------------
Generates a list of diverse, human-like Bing search queries.
Strategy:
  1. Tries to use an LLM (OpenAI-compatible via env var) if configured.
  2. Falls back to a large, curated static pool and samples from it.
"""

import random
import logging
import os
from config import MAX_SEARCHES

logger = logging.getLogger(__name__)

# ── Static query pool ─────────────────────────────────────────────────────────
# 140+ curated queries across diverse categories so the fallback is always rich.

_STATIC_QUERIES: list[str] = [
    # Tech
    "AI news 2025", "best Python tips", "ChatGPT uses", "top coding tools",
    "VS Code tricks", "Linux commands", "Docker basics", "cloud storage",
    "cybersecurity tips", "API tutorial", "web dev 2025", "GitHub tips",
    "React vs Vue", "Python vs Java", "best IDE 2025", "SQL basics",
    "CSS animations", "REST API guide", "machine learning", "deep learning",
    # Science
    "NASA news", "Mars mission", "black holes", "quantum physics",
    "DNA editing", "climate change", "ocean pollution", "solar energy",
    "space telescope", "nuclear fusion", "carbon capture", "dark matter",
    "asteroid mining", "bacteria facts", "human genome", "brain science",
    # Health
    "keto diet", "sleep tips", "mental health", "immunity foods",
    "yoga benefits", "vitamin D", "stress relief", "gut health",
    "intermittent fasting", "protein foods", "heart health", "back pain",
    # Finance
    "stock market", "crypto news", "index funds", "save money",
    "passive income", "gold prices", "inflation tips", "tax saving",
    "budget tips", "credit score", "ETF vs stocks", "compound interest",
    # General
    "world news", "history facts", "language learning", "book reviews",
    "travel tips", "cooking hacks", "car maintenance", "home decor",
    "fitness routine", "dog training", "cat facts", "bird watching",
    "chess openings", "coffee types", "tea benefits", "wine tasting",
    "photography tips", "drawing basics", "music theory", "film making",
]



def _llm_generate_queries(count: int) -> list[str] | None:
    """
    Optional: generate queries via OpenAI-compatible API.
    Set OPENAI_API_KEY in .env to enable. Returns None on failure/not configured.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    try:
        from openai import OpenAI  # type: ignore

        client = OpenAI(api_key=api_key)
        prompt = (
            f"Generate exactly {count} diverse, human-like Bing search queries. "
            "Cover topics like technology, science, history, health, finance, culture, "
            "and general knowledge. Return ONLY a plain numbered list, one query per line, "
            "no extra commentary."
        )
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9,
            max_tokens=1500,
        )
        raw = response.choices[0].message.content or ""
        queries: list[str] = []
        for line in raw.splitlines():
            line = line.strip()
            # Strip numbering like "1. " or "1) "
            if line and line[0].isdigit():
                line = line.split(".", 1)[-1].split(")", 1)[-1].strip()
            if line:
                queries.append(line)
        if len(queries) >= count // 2:  # Accept if at least half returned
            return queries[:count]
    except Exception as exc:  # noqa: BLE001
        logger.warning("LLM query generation failed: %s — using static pool.", exc)
    return None


def generate_queries() -> list[str]:
    """
    Return a shuffled list of up to MAX_SEARCHES search queries.
    Tries LLM first; falls back to the static pool.
    """
    count = MAX_SEARCHES

    logger.info("Generating %d search queries…", count)

    # 1. Try LLM
    queries = _llm_generate_queries(count)

    # 2. Fall back to static pool
    if not queries:
        logger.info("Using static query pool.")
        pool = _STATIC_QUERIES.copy()
        random.shuffle(pool)
        queries = pool[:count]

    random.shuffle(queries)
    logger.info("Generated %d queries.", len(queries))
    return queries
