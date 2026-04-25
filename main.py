"""
main.py
-------
Entry point for the Smart Search Assistant — Multi-Account Edition.

Runs Daily Bing searches for EVERY account listed in config.ACCOUNTS,
sequentially. Each account:
  1. Checks if it already ran today  (per-account 24h guard).
  2. Launches Edge with its own profile dir (signed-in session).
  3. Performs searches via the Bing search box.
  4. Auto-stops the moment the daily PC Rewards cap is hit.
  5. Saves its run timestamp.

Usage:
    python main.py
"""

import asyncio
import logging
import sys
from datetime import datetime, timezone

from config import ACCOUNTS, MAX_SEARCHES
from notifier import notify
from query_generator import generate_queries
from runner import run_searches
from storage import should_run, save_last_run

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("main")


async def run_account(account: dict) -> None:
    """Run full search session for one account."""
    name    = account["name"]
    email   = account["email"]
    profile = account["profile"]

    logger.info("=" * 60)
    logger.info("Account : %s (%s)", name, email)
    logger.info("=" * 60)

    if not should_run(name):
        logger.info("[%s] Already completed today — skipping.", name)
        return

    notify(
        f"Starting: {email}",
        f"Daily Bing search session starting for {email}.",
    )

    queries = generate_queries()
    await run_searches(queries, profile_dir=profile, account_name=name)

    save_last_run(name)
    notify(
        f"Done: {email}",
        f"Daily searches complete for {email}. Check Rewards!",
    )


async def main() -> None:
    start = datetime.now(timezone.utc)
    logger.info("=" * 60)
    logger.info("Smart Search Assistant  |  Multi-Account Edition")
    logger.info("Started: %s", start.isoformat())

    target = sys.argv[1].lower() if len(sys.argv) > 1 else None

    if target:
        accounts_to_run = [a for a in ACCOUNTS if a["name"].lower() == target or a["email"].lower() == target]
        logger.info("Target Account: %s", target)
    else:
        accounts_to_run = ACCOUNTS
        logger.info("Accounts: %s", ", ".join(a["email"] for a in ACCOUNTS))
    logger.info("=" * 60)

    if not accounts_to_run and target:
        logger.error("Could not find any account matching: %s", target)
        return

    for account in accounts_to_run:
        await run_account(account)

    logger.info("=" * 60)
    logger.info("All selected accounts processed. Session finished.")
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
