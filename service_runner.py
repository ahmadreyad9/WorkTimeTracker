import argparse
import signal
import sys
import time
from datetime import datetime
from app.config import TIMEZONE
from app.db import init_db
from app.sessions import start_session, stop_session

_running = True
_employee = None

def _handle_stop(signum, frame):
    global _running
    _running = False

def main():
    global _employee
    parser = argparse.ArgumentParser(description="Headless WorkTimeTracker service runner")
    parser.add_argument("--employee", required=True, help="Employee code (e.g., 'EMP001 - Ahmad')")
    args = parser.parse_args()
    _employee = args.employee

    init_db()

    # start session on service start
    ok, msg = start_session(_employee, started_by="auto", reason="service start")
    # print to stdout so NSSM can log if configured
    print(f"[{datetime.now(TIMEZONE)}] start_session: {ok} {msg}", flush=True)

    # handle stop signals from NSSM/SCM
    signal.signal(signal.SIGINT, _handle_stop)
    signal.signal(signal.SIGTERM, _handle_stop)

    try:
        # idle loop
        while _running:
            time.sleep(1)
    finally:
        ok2, msg2 = stop_session(_employee, stopped_by="auto", reason="service stop")
        print(f"[{datetime.now(TIMEZONE)}] stop_session: {ok2} {msg2}", flush=True)

if __name__ == "__main__":
    main()