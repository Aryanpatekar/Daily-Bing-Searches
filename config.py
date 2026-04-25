"""
config.py
---------
Loads all configuration settings from .env.
Multi-account support: each account has its own Edge profile directory.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR        = Path(os.path.dirname(os.path.abspath(__file__)))
LAST_RUN_FILE   = str(BASE_DIR / "last_run.json")

# ── Search settings ──────────────────────────────────────────────────────────
MAX_SEARCHES        : int   = int(os.getenv("MAX_SEARCHES", "65"))
MIN_DELAY           : float = float(os.getenv("MIN_DELAY", "8"))
MAX_DELAY           : float = float(os.getenv("MAX_DELAY", "12"))
RUN_INTERVAL_HOURS  : int   = 24

# ── Browser settings ─────────────────────────────────────────────────────────
USE_EDGE            : bool  = os.getenv("USE_EDGE", "true").strip().lower() in ("true","1")
BING_URL            : str   = "https://www.bing.com"
BROWSER_HEADLESS    : bool  = False
EDGE_USER_DATA_DIR  : str   = r"C:\Users\asus\AppData\Local\Microsoft\Edge\User Data"

# ── Multi-account list ───────────────────────────────────────────────────────
# Each entry: {"name": str, "email": str, "profile": absolute path str}
ACCOUNTS: list[dict] = [
    {
        "name"    : "vinexstar",
        "email"   : os.getenv("ACCOUNT_VINEXSTAR_EMAIL", "vinexstar67@gmail.com"),
        "profile" : os.getenv("ACCOUNT_VINEXSTAR_PROFILE", "Profile 4"),
    },
    {
        "name"    : "aryan",
        "email"   : os.getenv("ACCOUNT_ARYAN_EMAIL", "aryanpatekar53@outlook.com"),
        "profile" : os.getenv("ACCOUNT_ARYAN_PROFILE", "Default"),
    },
    {
        "name"    : "patekararyan07",
        "email"   : os.getenv("ACCOUNT_PATEKARARYAN07_EMAIL", "patekararyan07@gmail.com"),
        "profile" : os.getenv("ACCOUNT_PATEKARARYAN07_PROFILE", "Profile 2"),
    },
]
