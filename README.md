# Smart Search Assistant (Multi-Account Bing Rewards Bot)

A Windows Python automation tool that performs daily Bing searches for multiple Microsoft accounts to collect Microsoft Rewards PC search points.

It uses Microsoft Edge profiles, checks if an account already ran in the last 24 hours, generates search queries, runs searches with human-like delays, and can stop early if the daily rewards cap is reached.

## What This Project Does

For each account in your config:

1. Checks last run timestamp (24-hour guard).
2. Skips the account if it already ran recently.
3. Opens Edge with that account profile.
4. Performs Bing searches through the search box.
5. Tries to read Rewards progress from Bing Rewards API.
6. Stops early if daily cap is reached (when API is available).
7. Saves the new last-run timestamp.
8. Sends desktop start/end notifications.

## Main Features

- Multi-account support (run accounts one by one in a single session)
- Per-account cooldown guard (default: 24 hours)
- Real Edge profile support (keeps signed-in sessions)
- Human-like typing and randomized delays
- Desktop notifications (via plyer)
- Optional LLM-generated search queries (OpenAI key optional)
- Fallback to curated static query pool if LLM is unavailable
- Detailed terminal logs for every step

## Project Structure

- `main.py`: Entry point; loops through accounts and runs each account flow.
- `config.py`: Loads environment variables and constants.
- `runner.py`: Browser automation, Rewards checks, and search execution.
- `query_generator.py`: Generates queries (LLM first, static fallback).
- `storage.py`: Reads/writes `last_run.json` per account.
- `notifier.py`: Desktop notifications and console notify output.
- `setup_login.py`: One-time helper to open account profile and sign in manually.
- `test_rewards.py`: Quick script to test Rewards API response with active Edge/CDP.
- `requirements.txt`: Python dependencies.
- `.env`: User configuration values.
- `last_run.json`: Stores last run timestamps by account.
- `logs.txt`: Previous log history (if you choose to log there in your setup).
- `data/`: Profile data directories and browser data storage.

## Requirements

- Windows OS
- Python 3.10+ recommended
- Microsoft Edge installed at:
  - `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`
- Internet connection

## Installation

From project root:

```powershell
pip install -r requirements.txt
```

Install Playwright browser dependencies (recommended once):

```powershell
playwright install
```

## Configuration (.env)

Example values already used in your project:

```env
MAX_SEARCHES=65
MIN_DELAY=5
MAX_DELAY=8
USE_EDGE=true

ACCOUNT_VINEXSTAR_EMAIL=vinexstar67@gmail.com
ACCOUNT_VINEXSTAR_PROFILE=Profile 4

ACCOUNT_ARYAN_EMAIL=aryanpatekar53@outlook.com
ACCOUNT_ARYAN_PROFILE=Default

# Optional
# OPENAI_API_KEY=sk-...
```

### Config Meaning

- `MAX_SEARCHES`: Max queries to attempt per account session.
- `MIN_DELAY` / `MAX_DELAY`: Random pause range between searches (seconds).
- `USE_EDGE=true`: Uses Edge + CDP flow from `runner.py`.
- `ACCOUNT_*_PROFILE`: Edge profile directory name (for example `Default`, `Profile 4`).
- `OPENAI_API_KEY`: Optional, enables LLM query generation.

## First-Time Setup (Important)

Before daily automation, each account must be signed in once in its profile.

Run:

```powershell
python setup_login.py vinexstar
```

and

```powershell
python setup_login.py aryan
```

What to do when Edge opens:

1. Sign in to the matching Microsoft account.
2. Open Bing and verify account is logged in.
3. Return to terminal and press `Ctrl+C` to close helper script.

This saves session cookies in the profile so daily runs can reuse login.

## Daily Run

Run the full multi-account automation:

```powershell
python main.py
```

## Typical Runtime Behavior

You will see logs like:

- Session start header
- Account details
- Skip message if account ran recently
- Query generation count
- Edge launch and CDP connection
- Search progress `[n/total]`
- Rewards progress if API is available
- Session completion and notification

## How the 24-Hour Guard Works

`storage.py` stores timestamps in `last_run.json` like:

```json
{
  "vinexstar": "2026-04-23T03:00:00+00:00",
  "aryan": "2026-04-23T03:15:00+00:00"
}
```

If an account ran less than 24 hours ago, it is skipped automatically.

## Query Generation Logic

`query_generator.py` does:

1. If `OPENAI_API_KEY` exists: tries OpenAI query generation.
2. If unavailable/fails: uses static curated query list.
3. Shuffles queries and returns up to `MAX_SEARCHES`.

## Rewards Detection Logic

`runner.py` calls:

- `https://rewards.bing.com/api/getuserinfo?type=1`

If this API returns PC progress/max points:

- Script can stop early once daily cap is reached.

If API is unavailable:

- Script continues until full query list completes.

## Troubleshooting

### 1) Edge does not launch

Check `EDGE_EXE` path in `runner.py` and `setup_login.py`:

- `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`

If your Edge path is different, update both files.

### 2) CDP connection failed

Possible reasons:

- Edge startup blocked by antivirus/policies
- Another process already using port `9222`
- Edge closed too early

Try rerunning, and close old Edge instances first.

### 3) Account keeps skipping

Open `last_run.json` and check timestamps.

To force a rerun for testing:

- remove that account key from `last_run.json`, or
- set old timestamp manually.

### 4) Rewards API unavailable

This can happen by region/session/API restrictions. The script still performs searches; it just cannot auto-stop at cap.

### 5) Notifications not showing

`plyer` may not work on some systems/policies. Core automation still runs.

### 6) Slow runs

Runtime roughly equals:

- `MAX_SEARCHES * average_delay` + browser/search overhead

With 65 searches and 5-8 sec delay, expect several minutes per account.

## Safety, Policy, and Responsibility

Use this project responsibly and in compliance with Microsoft Rewards and Bing terms of service.

You are responsible for:

- account security
- usage limits
- legal/terms compliance
- avoiding disruptive automation behavior

## Recommended Improvements (Optional)

- Add rotating User-Agent profiles
- Add retry/backoff for transient search failures
- Add richer logs per account into separate files
- Add CLI flags (single-account mode, force-run mode)
- Add tests for `storage.py` and query generation behavior

## Quick Start Summary

1. Install dependencies.
2. Configure `.env` accounts and settings.
3. Run `setup_login.py <account_name>` once per account.
4. Run `python main.py` daily.
5. Check terminal output and `last_run.json`.

## License

No license file is currently defined in this repository. Add one if you plan to share/distribute publicly.
