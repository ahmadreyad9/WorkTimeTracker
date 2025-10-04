try:
    import tkinter as tk
    from tkinter import ttk, messagebox
except Exception as e:
    raise RuntimeError("Tkinter is not available.") from e

from datetime import datetime, timedelta
from .config import TIMEZONE
from .sessions import start_session, stop_session, current_open_session
from .exporter import export_month, seconds_to_hms
from .db import connect


class TrackerApp:
    def __init__(self, employee_code: str):
        self.employee_code = employee_code
        self.root = tk.Tk()
        self.root.title("WorkTimeTracker")
        self.root.geometry("760x520")
        self.root.minsize(680, 480)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # ---------- styles ----------
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass  # use default
        style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("Subtle.TLabel", foreground="#666")
        style.configure("Card.TLabelframe", padding=12)
        style.configure("Card.TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        style.configure("Big.TButton", padding=10)
        style.configure("Status.TLabel", font=("Segoe UI", 10, "bold"))

        # ---------- layout root ----------
        wrap = ttk.Frame(self.root, padding=14)
        wrap.pack(fill="both", expand=True)

        # header
        header = ttk.Frame(wrap)
        header.pack(fill="x")
        ttk.Label(header, text="WorkTimeTracker", style="Header.TLabel").pack(side="left")
        ttk.Label(header, text=f"  •  Employee: {self.employee_code}", style="Subtle.TLabel").pack(side="left")
        self.status_var = tk.StringVar(value="Stopped")
        self.status_badge = ttk.Label(header, textvariable=self.status_var, style="Status.TLabel")
        self.status_badge.pack(side="right")

        ttk.Separator(wrap).pack(fill="x", pady=10)

        # top cards
        top = ttk.Frame(wrap)
        top.pack(fill="x")

        # controls card
        ctrl = ttk.Labelframe(top, text="Controls", style="Card.TLabelframe")
        ctrl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.btn_start = ttk.Button(ctrl, text="Start (F9)", style="Big.TButton", command=self.start_manual)
        self.btn_stop  = ttk.Button(ctrl, text="Stop (F10)", style="Big.TButton", command=self.stop_manual)
        self.btn_start.grid(row=0, column=0, padx=(0,8), pady=(2,6), sticky="w")
        self.btn_stop.grid(row=0, column=1, padx=(0,8), pady=(2,6), sticky="w")

        # live timer
        ttk.Label(ctrl, text="Current session:", style="Subtle.TLabel").grid(row=1, column=0, sticky="w")
        self.timer_var = tk.StringVar(value="00:00:00")
        ttk.Label(ctrl, textvariable=self.timer_var, font=("Consolas", 14, "bold")).grid(row=1, column=1, sticky="w")

        # export card
        exp = ttk.Labelframe(top, text="Export", style="Card.TLabelframe")
        exp.pack(side="left", fill="x", expand=True)

        now = datetime.now(TIMEZONE)
        self.year_var = tk.IntVar(value=now.year)
        self.month_var = tk.IntVar(value=now.month)

        # month/year pickers
        ttk.Label(exp, text="Year").grid(row=0, column=0, sticky="w")
        year_box = ttk.Combobox(exp, width=8, textvariable=self.year_var,
                                values=[now.year-1, now.year, now.year+1], state="readonly")
        year_box.grid(row=0, column=1, padx=(6,12), sticky="w")

        ttk.Label(exp, text="Month").grid(row=0, column=2, sticky="w")
        month_box = ttk.Combobox(exp, width=6, textvariable=self.month_var,
                                 values=list(range(1,13)), state="readonly")
        month_box.grid(row=0, column=3, padx=(6,12), sticky="w")

        ttk.Button(exp, text="Export XLSX", command=self.export_selected).grid(row=0, column=4, padx=(4,0))

        # sessions today card
        table_card = ttk.Labelframe(wrap, text="Today’s Sessions", style="Card.TLabelframe")
        table_card.pack(fill="both", expand=True, pady=(10,0))

        cols = ("start", "end", "dur", "by", "reason")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", height=10)
        self.tree.heading("start", text="Start")
        self.tree.heading("end",   text="End")
        self.tree.heading("dur",   text="Duration")
        self.tree.heading("by",    text="Started By")
        self.tree.heading("reason",text="Reason")
        self.tree.column("start", width=170)
        self.tree.column("end",   width=170)
        self.tree.column("dur",   width=100)
        self.tree.column("by",    width=90)
        self.tree.column("reason", width=220)
        self.tree.pack(fill="both", expand=True)
        ttk.Label(table_card, text="Auto-refreshed every second.", style="Subtle.TLabel").pack(anchor="w", pady=(6,0))

        # footer totals
        footer = ttk.Frame(wrap)
        footer.pack(fill="x", pady=(8,0))
        self.today_total_var = tk.StringVar(value="Today: 00:00:00")
        self.month_total_var = tk.StringVar(value="This month: 00:00:00")
        ttk.Label(footer, textvariable=self.today_total_var).pack(side="left")
        ttk.Label(footer, textvariable=self.month_total_var).pack(side="left", padx=(14,0))

        # keybinds
        self.root.bind("<F9>",  lambda e: self.start_manual())
        self.root.bind("<F10>", lambda e: self.stop_manual())

        # auto-start on launch
        ok, msg = start_session(self.employee_code, started_by="auto", reason="app launch")
        self.set_status_running(ok, msg)

        # kick off refresh loop
        self._refresh_ui_loop()

    # -------- actions --------
    def start_manual(self):
        ok, msg = start_session(self.employee_code, started_by="manual", reason="manual start")
        self.set_status_running(ok, msg)

    def stop_manual(self):
        ok, msg = stop_session(self.employee_code, stopped_by="manual", reason="manual stop")
        self.set_status_stopped(msg)

    def export_selected(self):
        y, m = int(self.year_var.get()), int(self.month_var.get())
        try:
            out = export_month(self.employee_code, y, m)
            messagebox.showinfo("Exported", f"Saved to:\n{out}")
        except Exception as e:
            messagebox.showerror("Export failed", str(e))

    # -------- helpers --------
    def set_status_running(self, ok: bool, msg: str):
        self.status_var.set("Running" if ok else "Running?")
        self.status_badge.configure(foreground="#0a7", textvariable=self.status_var)
        self.status_var.set(msg if not ok else "Running")

    def set_status_stopped(self, msg: str):
        self.status_var.set("Stopped")
        self.status_badge.configure(foreground="#a00", textvariable=self.status_var)

    def _refresh_ui_loop(self):
        """Update timer, table, and totals every ~1s."""
        try:
            self._update_timer_and_table()
        finally:
            self.root.after(1000, self._refresh_ui_loop)

    def _update_timer_and_table(self):
        # timer: if there is an open session, show elapsed
        with connect() as conn:
            row = current_open_session(conn, self.employee_code)
        if row:
            _, start_iso, _ = row
            start_dt = datetime.fromisoformat(start_iso).astimezone(TIMEZONE)
            elapsed = int((datetime.now(TIMEZONE) - start_dt).total_seconds())
            self.timer_var.set(seconds_to_hms(elapsed))
            self.status_var.set("Running")
        else:
            self.timer_var.set("00:00:00")
            # keep status label as-is

        # refresh today's table + totals
        self._reload_today()

    def _reload_today(self):
        # clear
        for i in self.tree.get_children():
            self.tree.delete(i)

        # time bounds for today
        now = datetime.now(TIMEZONE)
        start_day = datetime(now.year, now.month, now.day, tzinfo=TIMEZONE)
        end_day = start_day + timedelta(days=1)

        total_today = 0
        with connect() as conn:
            rows = conn.execute(
                """
                SELECT start_iso, end_iso, duration_sec, started_by, reason
                FROM sessions
                WHERE employee_code=? AND start_iso >= ? AND start_iso < ?
                ORDER BY start_iso ASC
                """,
                (self.employee_code, start_day.isoformat(), end_day.isoformat()),
            ).fetchall()

        for (start_iso, end_iso, duration, started_by, reason) in rows:
            start_local = datetime.fromisoformat(start_iso).astimezone(TIMEZONE).replace(tzinfo=None)
            if end_iso:
                end_local = datetime.fromisoformat(end_iso).astimezone(TIMEZONE).replace(tzinfo=None)
                dur_txt = seconds_to_hms(duration or 0)
                total_today += int(duration or 0)
            else:
                end_local = None
                dur_txt = "Running…"

            self.tree.insert(
                "",
                "end",
                values=(
                    start_local.strftime("%Y-%m-%d %H:%M:%S"),
                    end_local.strftime("%Y-%m-%d %H:%M:%S") if end_local else "",
                    dur_txt,
                    started_by,
                    (reason or ""),
                ),
            )

        # today total
        self.today_total_var.set(f"Today: {seconds_to_hms(total_today)}")

        # month total (closed sessions only)
        month_start = datetime(now.year, now.month, 1, tzinfo=TIMEZONE)
        next_month = datetime(now.year + (now.month == 12), (now.month % 12) + 1, 1, tzinfo=TIMEZONE)
        with connect() as conn:
            rows = conn.execute(
                """
                SELECT COALESCE(SUM(duration_sec),0) FROM sessions
                WHERE employee_code=? AND start_iso >= ? AND start_iso < ? AND end_iso IS NOT NULL
                """,
                (self.employee_code, month_start.isoformat(), next_month.isoformat()),
            ).fetchone()
        monthly_seconds = int(rows[0] or 0)
        self.month_total_var.set(f"This month: {seconds_to_hms(monthly_seconds)}")

    # -------- lifecycle --------
    def on_close(self):
        try:
            stop_session(self.employee_code, stopped_by="auto", reason="app exit")
        except Exception:
            pass
        self.root.destroy()

    def run(self):
        self.root.mainloop()