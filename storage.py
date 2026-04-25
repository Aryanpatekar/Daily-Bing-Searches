"""
storage.py
----------
Per-account last-run tracking.
last_run.json format:
{
  "vinexstar": "2026-04-23T02:00:00+00:00",
  "aryan":     "2026-04-23T02:15:00+00:00"
}
"""

import json
import logging
import os
from datetime import datetime, timezone, timedelta
from config import LAST_RUN_FILE, RUN_INTERVAL_HOURS

logger = logging.getLogger(__name__)


def _load() -> dict:
    if not os.path.exists(LAST_RUN_FILE):
        return {}
    try:
        with open(LAST_RUN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        logger.warning("Could not read last_run.json: %s", exc)
        return {}


def _save(data: dict) -> None:
    with open(LAST_RUN_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def should_run(account_name: str) -> bool:
    """Return True if account has NOT run today (local calendar day)."""
    data = _load()
    raw = data.get(account_name)
    if not raw:
        logger.info("[%s] No previous run — will execute.", account_name)
        return True
    try:
        last = datetime.fromisoformat(raw)
        if last.tzinfo is None:
            last = last.replace(tzinfo=timezone.utc)
        
        now_local = datetime.now().astimezone()
        last_local = last.astimezone()
        
        if last_local.date() < now_local.date():
            logger.info("[%s] Last run was on %s, today is %s — will execute.", account_name, last_local.date(), now_local.date())
            return True
        
        logger.info("[%s] Already completed today (%s) — skipping.", account_name, last_local.date())
        return False
    except Exception as exc:
        logger.warning("[%s] Timestamp parse error: %s — will execute.", account_name, exc)
        return True


def save_last_run(account_name: str) -> None:
    """Save current UTC time as last run for this account."""
    data = _load()
    data[account_name] = datetime.now(timezone.utc).isoformat()
    _save(data)
    logger.info("[%s] Saved last_run timestamp.", account_name)
