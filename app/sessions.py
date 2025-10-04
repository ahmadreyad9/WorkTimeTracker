from __future__ import annotations
from datetime import datetime, timedelta
from typing import Optional, Tuple
from .config import TIMEZONE, LOG_PATH
from .db import connect
from .hmac_util import sign_row

def now_ts() -> datetime:
    return datetime.now(TIMEZONE)

def _append_log(line: str) -> None:
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def ensure_employee(conn, code: str) -> None:
    cur = conn.execute("SELECT 1 FROM employees WHERE code=?", (code,))
    if not cur.fetchone():
        conn.execute(
            "INSERT INTO employees(code, created_at) VALUES(?, ?)",
            (code, now_ts().isoformat()),
        )

def current_open_session(conn, employee_code: str):
    cur = conn.execute(
        "SELECT id, start_iso, started_by FROM sessions "
        "WHERE employee_code=? AND end_iso IS NULL "
        "ORDER BY id DESC LIMIT 1",
        (employee_code,),
    )
    return cur.fetchone()  # None or (id, start_iso, started_by)

def start_session(employee_code: str, started_by: str = "auto", reason: Optional[str] = None) -> Tuple[bool, str]:
    ts = now_ts().isoformat()
    with connect() as conn:
        ensure_employee(conn, employee_code)
        open_sess = current_open_session(conn, employee_code)
        if open_sess:
            return False, f"Session already running since {open_sess[1]} (started_by={open_sess[2]})."
        sig = sign_row(employee_code, ts, None)
        conn.execute(
            """
            INSERT INTO sessions(
                employee_code, start_iso, end_iso, duration_sec,
                started_by, stopped_by, reason, signature, created_at, updated_at
            ) VALUES(?,?,?,?,?,?,?,?,?,?)
            """,
            (employee_code, ts, None, None, started_by, None, reason, sig, ts, ts),
        )
    _append_log(f"START|{employee_code}|{ts}|{started_by}|{reason or ''}")
    return True, f"Started at {ts}"

def stop_session(employee_code: str, stopped_by: str = "auto", reason: Optional[str] = None) -> Tuple[bool, str]:
    ts_end = now_ts()
    with connect() as conn:
        row = current_open_session(conn, employee_code)
        if not row:
            return False, "No active session to stop."
        sess_id, start_iso, _ = row
        dt_start = datetime.fromisoformat(start_iso)
        duration = int((ts_end - dt_start).total_seconds())
        end_iso = ts_end.isoformat()
        from .hmac_util import sign_row  # local import to avoid cycles
        sig = sign_row(employee_code, start_iso, end_iso)
        conn.execute(
            """
            UPDATE sessions
            SET end_iso=?, duration_sec=?, stopped_by=?, reason=?, signature=?, updated_at=?
            WHERE id=?
            """,
            (end_iso, duration, stopped_by, reason, sig, end_iso, sess_id),
        )
    h = duration // 3600
    m = (duration % 3600) // 60
    s = duration % 60
    _append_log(f"STOP|{employee_code}|{end_iso}|{stopped_by}|{reason or ''}")
    return True, f"Stopped at {end_iso} (duration {h:02d}:{m:02d}:{s:02d})"