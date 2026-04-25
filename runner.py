"""
runner.py
---------
Runs Bing searches for a single account profile.
- Types queries into the Bing search box (required for Rewards).
- Checks Rewards API after each search and stops when daily cap is hit.
- Accepts a profile_dir so it can run for any account.
"""

import asyncio
import logging
import random
import subprocess
import time

from playwright.async_api import async_playwright, BrowserContext, Browser, Page

from config import BING_URL, MAX_DELAY, MIN_DELAY, BROWSER_HEADLESS, USE_EDGE, EDGE_USER_DATA_DIR

logger = logging.getLogger(__name__)

CDP_PORT    = 9222
CDP_URL     = f"http://localhost:{CDP_PORT}"
EDGE_EXE    = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
REWARDS_API = "https://rewards.bing.com/api/getuserinfo?type=1"

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36 Edg/124.0.0.0"
)


# ── Rewards API ───────────────────────────────────────────────────────────────

async def _get_pc_points(page: Page) -> tuple[int, int]:
    """Returns (progress, max) for PC searches. (-1,-1) if unavailable."""
    try:
        # Use Playwright's own API request context to bypass page-level CORS and ad-blockers!
        resp = await page.context.request.get(REWARDS_API)
        if not resp.ok:
            logger.warning("Rewards API HTTP Error: %s", resp.status)
            return -1, -1

        data = await resp.json()
        
        # Some accounts show up differently, let's catch standard errors
        if "error" in data:
            logger.warning("Rewards API returned error JSON: %s", data["error"])
            return -1, -1

        counters = data.get("dashboard",{}).get("userStatus",{}).get("counters",{})
        pc = counters.get("pcSearch", [])
        prog = sum(i.get("pointProgress", 0) for i in pc)
        mx   = sum(i.get("pointProgressMax", 0) for i in pc)
        
        if mx == 0:
            logger.warning("Rewards API claims 0 max points! Debugging output:")
            logger.warning("Dashboard keys: %s", list(data.get("dashboard",{}).keys()))
            logger.warning("PC search raw object: %s", pc)

        return prog, mx
    except Exception as exc:
        logger.debug("Rewards API python exception: %s", exc)
        return -1, -1


# ── Search box ────────────────────────────────────────────────────────────────

async def _search(page: Page, query: str) -> None:
    if not page.url.startswith(BING_URL) or "/search" in page.url:
        await page.goto(BING_URL, wait_until="domcontentloaded", timeout=20_000)
    try:
        box = page.locator("#sb_form_q")
        await box.wait_for(state="visible", timeout=10_000)
        await box.click(click_count=3)
        await page.keyboard.press("Control+A")
        await page.keyboard.press("Backspace")
        for ch in query:
            await page.keyboard.type(ch, delay=random.randint(50, 150))
        await asyncio.sleep(random.uniform(0.3, 0.8))
        await page.keyboard.press("Enter")
        await page.wait_for_load_state("domcontentloaded", timeout=20_000)
        logger.info("Searched (search box): %s", query)
    except Exception as exc:
        import urllib.parse
        logger.warning("Fallback URL: %s", exc)
        await page.goto(f"{BING_URL}/search?q={urllib.parse.quote_plus(query)}",
                        wait_until="domcontentloaded", timeout=20_000)
        logger.info("Searched (URL fallback): %s", query)


async def _stealth(page: Page) -> None:
    await page.add_init_script("""
        Object.defineProperty(navigator,'webdriver',{get:()=>undefined});
        Object.defineProperty(navigator,'plugins',{get:()=>[1,2,3]});
        Object.defineProperty(navigator,'languages',{get:()=>['en-US','en']});
        window.chrome={runtime:{}};
    """)


# ── Browser ───────────────────────────────────────────────────────────────────

def _launch_edge(profile_dir: str) -> None:
    logger.info("Killing existing Edge processes to enable debug mode...")
    subprocess.run(["taskkill", "/F", "/IM", "msedge.exe"], capture_output=True)
    time.sleep(2)

    logger.info("Launching Edge | profile: %s", profile_dir)
    subprocess.Popen(
        [EDGE_EXE, f"--remote-debugging-port={CDP_PORT}",
         f"--user-data-dir={EDGE_USER_DATA_DIR}",
         f"--profile-directory={profile_dir}",
         "--no-first-run", "--start-maximized", BING_URL],
        shell=False,
    )
    time.sleep(4)


async def _build_context(pw, profile_dir: str) -> tuple[Browser | None, BrowserContext]:
    if USE_EDGE:
        _launch_edge(profile_dir)
        try:
            browser = await pw.chromium.connect_over_cdp(CDP_URL)
            ctx = browser.contexts[0] if browser.contexts else await browser.new_context()
            logger.info("Connected via CDP.")
            return browser, ctx
        except Exception as exc:
            logger.warning("CDP failed: %s — Chromium fallback.", exc)

    from pathlib import Path
    Path(profile_dir).mkdir(parents=True, exist_ok=True)
    ctx = await pw.chromium.launch_persistent_context(
        profile_dir, headless=BROWSER_HEADLESS,
        args=["--start-maximized"], no_viewport=True,
        user_agent=_USER_AGENT,
        ignore_default_args=["--enable-automation"],
    )
    return None, ctx


# ── Main entry ────────────────────────────────────────────────────────────────

async def run_searches(queries: list[str], profile_dir: str, account_name: str) -> None:
    """Run searches for one account. Stops automatically at Rewards cap."""

    logger.info("=" * 50)
    logger.info("Account  : %s", account_name)
    logger.info("Profile  : %s", profile_dir)
    logger.info("Queries  : %d available", len(queries))
    logger.info("=" * 50)

    async with async_playwright() as pw:
        browser, context = await _build_context(pw, profile_dir)
        pages = context.pages
        page: Page = pages[0] if pages else await context.new_page()
        await _stealth(page)

        if not page.url.startswith(BING_URL) or "/search" in page.url:
            await page.goto(BING_URL, wait_until="domcontentloaded", timeout=15_000)

        # Check initial rewards state
        prog, mx = await _get_pc_points(page)
        if mx > 0:
            logger.info("[%s] Rewards PC: %d/%d pts earned today.", account_name, prog, mx)
            if prog >= mx:
                logger.info("[%s] Daily cap already reached — skipping.", account_name)
                if browser: await browser.close()
                else: await context.close()
                return
        else:
            logger.info("[%s] Rewards API unavailable — will search full list.", account_name)

        total = len(queries)
        for idx, query in enumerate(queries, 1):
            try:
                logger.info("[%s] [%d/%d] %s", account_name, idx, total, query)
                await _search(page, query)

                prog, mx = await _get_pc_points(page)
                if mx > 0:
                    logger.info("[%s] Rewards: %d/%d pts | %d remaining",
                                account_name, prog, mx, mx - prog)
                    if prog >= mx:
                        logger.info("[%s] Daily cap reached! Stopping early.", account_name)
                        break

                await asyncio.sleep(random.uniform(MIN_DELAY, MAX_DELAY))

            except asyncio.CancelledError:
                logger.warning("[%s] Cancelled at query %d/%d.", account_name, idx, total)
                break
            except Exception as exc:
                logger.error("[%s] Error on '%s': %s", account_name, query, exc)
                await asyncio.sleep(5)

        logger.info("[%s] Session complete.", account_name)
        if browser: await browser.close()
        else: await context.close()
