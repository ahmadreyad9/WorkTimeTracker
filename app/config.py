from pathlib import Path
import os
import sys
import zoneinfo

# ---- App identifiers ----
APP_NAME = "WorkTimeTracker"
DEFAULT_SECRET_ENV = "WORKTIME_HMAC_SECRET"   # used by hmac_util.py

# ---- Paths ----
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH    = BASE_DIR / "worktime.db"
LOG_PATH   = BASE_DIR / "worktime_append_only.log"
OUTPUT_DIR = BASE_DIR / "output"

# ---- Time zone ----
TIMEZONE = zoneinfo.ZoneInfo("Asia/Amman")

# ---- Ensure folders exist ----
os.makedirs(BASE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)