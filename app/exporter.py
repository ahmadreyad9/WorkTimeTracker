from datetime import datetime
import pandas as pd

from .config import TIMEZONE, OUTPUT_DIR
from .db import connect
from .hmac_util import verify_row


def seconds_to_hms(sec: int) -> str:
    """Pretty HH:MM:SS."""
    if sec is None:
        return ""
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def _to_naive_local(iso_str: str | None):
    """ISO → local tz, drop tzinfo (Excel likes naive)."""
    if not iso_str:
        return None
    dt = datetime.fromisoformat(iso_str)
    dt_local = dt.astimezone(TIMEZONE)
    return dt_local.replace(tzinfo=None)


def export_month(employee_code: str, year: int, month: int) -> str:
    """Build Sessions/Daily Totals/Summary and write XLSX."""
    # month window
    start_q = datetime(year, month, 1, tzinfo=TIMEZONE)
    end_q = datetime(year + (month == 12), (month % 12) + 1, 1, tzinfo=TIMEZONE)

    # fetch rows
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT start_iso, end_iso, duration_sec, started_by, stopped_by, reason, signature
            FROM sessions
            WHERE employee_code=? AND start_iso >= ? AND start_iso < ?
            ORDER BY start_iso ASC
            """,
            (employee_code, start_q.isoformat(), end_q.isoformat()),
        ).fetchall()

    # normalize rows
    records = []
    for (start_iso, end_iso, duration, started_by, stopped_by, reason, sig) in rows:
        start_dt = _to_naive_local(start_iso)
        end_dt = _to_naive_local(end_iso)
        ok_sig = verify_row(employee_code, start_iso, end_iso, sig)
        records.append(
            {
                "Date": start_dt.date() if start_dt else None,
                "Start": start_dt,
                "End": end_dt,
                "Duration (h:m:s)": seconds_to_hms(duration) if duration else "",
                "Seconds": duration or 0,
                "Started By": started_by,
                "Stopped By": stopped_by or "",
                "Reason": reason or "",
                "Signature OK": "OK" if ok_sig else "TAMPERED",
            }
        )

    df = pd.DataFrame(records)

    # daily rollup
    if not df.empty:
        daily = (
            df.groupby("Date")["Seconds"]
            .sum()
            .reset_index()
            .rename(columns={"Seconds": "Seconds (Daily Total)"})
        )
        daily["Daily Total (h:m:s)"] = daily["Seconds (Daily Total)"].apply(seconds_to_hms)
        monthly_seconds = int(daily["Seconds (Daily Total)"].sum())
    else:
        daily = pd.DataFrame(columns=["Date", "Seconds (Daily Total)", "Daily Total (h:m:s)"])
        monthly_seconds = 0

    out_path = OUTPUT_DIR / f"worktime_{employee_code}_{year}-{month:02d}.xlsx"

    # write with formats + widths
    with pd.ExcelWriter(
        out_path,
        engine="xlsxwriter",
        date_format="yyyy-mm-dd",
        datetime_format="yyyy-mm-dd hh:mm:ss",
    ) as writer:
        df.to_excel(writer, sheet_name="Sessions", index=False)
        daily.to_excel(writer, sheet_name="Daily Totals", index=False)

        summary = pd.DataFrame(
            [
                {
                    "Employee": employee_code,
                    "Year": year,
                    "Month": month,
                    "Monthly Seconds": monthly_seconds,
                    "Monthly Total (h:m:s)": seconds_to_hms(monthly_seconds),
                }
            ]
        )
        summary.to_excel(writer, sheet_name="Summary", index=False)

        # tweak sheets
        ws1 = writer.sheets["Sessions"]
        ws1.set_column("A:A", 12)   # Date
        ws1.set_column("B:C", 22)   # Start/End
        ws1.set_column("D:D", 18)   # Duration
        ws1.set_column("E:E", 12)   # Seconds
        ws1.set_column("F:I", 16)   # Others
        ws1.freeze_panes(1, 0)
        ws1.autofilter(0, 0, max(len(df), 1), max(df.shape[1] - 1, 0))

        ws2 = writer.sheets["Daily Totals"]
        ws2.set_column("A:A", 12)
        ws2.set_column("B:C", 20)
        ws2.freeze_panes(1, 0)
        ws2.autofilter(0, 0, max(len(daily), 1), max(daily.shape[1] - 1, 0))

        ws3 = writer.sheets["Summary"]
        ws3.set_column("A:E", 22)

    return str(out_path)