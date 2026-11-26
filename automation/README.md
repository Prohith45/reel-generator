# Reel Generator Automation System (Ubuntu Linux)

## Overview

Non-interactive automation pipeline that selects topics, generates reels, validates streams, and publishes to YouTube Shorts and Instagram Reels.

## Quick Start (Ubuntu 26.04 Zsh)

### 1. Verify Environment & Credentials
```zsh
cp -n .env.example .env
./reel doctor
./reel verify-auth
```
- **YouTube Shorts:** Requires `client_secret.json` and a valid refresh token in `config/token.json` / `.env` (run `./venv/bin/python get_youtube_token.py` if expired).
- **Instagram Reels:** Uses Instagrapi (`INSTAGRAM_USERNAME`, `INSTAGRAM_PASSWORD`, cached `config/session.json`) or Meta Graph API (`INSTAGRAM_ACCESS_TOKEN`, `INSTAGRAM_BUSINESS_ACCOUNT_ID`).

### 2. Test in Safe Mode (`--dry-run` / `--upload none`)
```zsh
# Full 3-step orchestrator without uploading
./reel p1 --topic "What is Quantum Computing" --upload none

# Dry-run upload simulation
./venv/bin/python automation/run_pipeline.py --topic "What is Quantum Computing" --dry-run
./venv/bin/python orchestrate.py --topic "What is Quantum Computing" --upload both --dry-run
```

## Architecture

```text
Topic Planner → Generator (./venv/bin/python) → FFprobe Validator → YouTube & Instagram Publishers
```

## Configuration

### Environment Variables (`.env`)
```env
GEMINI_API_KEY=your_gemini_api_key_here
SEARXNG_URL=http://127.0.0.1:8888

# YouTube OAuth2 (generated via ./venv/bin/python get_youtube_token.py)
YOUTUBE_CLIENT_ID=your_client_id
YOUTUBE_CLIENT_SECRET=your_client_secret
YOUTUBE_REFRESH_TOKEN=your_refresh_token

# Instagram (Instagrapi recommended for local MP4 uploads)
INSTAGRAM_USERNAME=your_instagram_handle
INSTAGRAM_PASSWORD=your_instagram_password
```

### Automation Config (`config/automation.yaml`)
Contains schedule cron expressions (`tuesday_cron`, `saturday_cron`, `timezone: "Asia/Kolkata"`), generation defaults (`duration_seconds`, `tts_engine`, `overlay`), and publisher toggles.

## Monitoring & Recovery

```zsh
# Check recent publishing history in SQLite
sqlite3 data/publishing_history.db "SELECT topic, youtube_status, instagram_status, generated_at FROM published_reels ORDER BY generated_at DESC LIMIT 5"

# Retry failed uploads
./venv/bin/python automation/run_pipeline.py --retry-failed

# Reset database (if needed)
rm -f data/publishing_history.db
```

- Logs: `logs/automation.log`, `outputs/script/orchestrator.log`, `outputs/script/reel_generator.log`.

## Scheduled Execution on Ubuntu (Cron)

No cron job is installed by default (`crontab -l`). To enable weekly Linux `cron` runs using `./venv/bin/python`:

```zsh
crontab -e
```

Add:
```cron
0 10 * * 2 cd /home/rohith/Downloads/reel && ./venv/bin/python automation/run_pipeline.py --llm api >> logs/cron.log 2>&1
0 10 * * 6 cd /home/rohith/Downloads/reel && ./venv/bin/python automation/run_pipeline.py --llm api >> logs/cron.log 2>&1
```

## Current Status
- **Dry-run & `--upload none`:** Verified working.
- **YouTube OAuth2 (`./reel verify-auth`):** Verified working (`youtube.upload` scope active via `.env` refresh token).
- **Instagram Instagrapi session:** Verified working (`config/session.json`).
- **Linux Cron:** Needs manual `crontab -e` installation if unattended weekly runs are desired (not installed by default).
