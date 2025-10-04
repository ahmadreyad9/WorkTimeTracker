# WorkTimeTracker (Tkinter + SQLite + Excel Export)

**WorkTimeTracker** is a simple desktop application that helps you track work sessions offline and generate clean, professional Excel reports.  
It is built with Python using Tkinter for the interface, SQLite for storage, and Pandas/XlsxWriter for reporting.

---

##  Features
- Start and stop work sessions (manual or automatic).
- Daily and monthly summaries with totals.
- Export to Excel with multiple sheets, filters, and freeze panes.
- Data integrity ensured with HMAC signatures and append-only logging.
- Fully offline (no internet connection required).

---

##  Tech Stack
- **Python 3.13**
- **Tkinter** (GUI)
- **SQLite (WAL mode)** for database
- **Pandas & XlsxWriter** for Excel export
- **PyInstaller** (optional, for building executables)

---

##  Quick Start (Run from Source)

```bash
# 1. Create a virtual environment (Windows PowerShell)
py -3 -m venv .venv
.\.venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python -m app.main
```

 On first run, the database file will be created automatically inside the project folder.

---

##  Security
For stronger data integrity, set an environment variable for the HMAC secret:

```powershell
setx WORKTIME_HMAC_SECRET "your-long-random-secret"
```

Restart your terminal after setting this variable.

---

##  Build Executable (Optional)
If you want to generate a Windows `.exe` file yourself:

```bash
pyinstaller --noconsole --onefile -n WorkTimeTracker app\main.py
```

The output will appear inside the `dist/` folder.  
 Do **not** commit `dist/` or `.exe` files to GitHub — they are ignored via `.gitignore`.


##  Folder Structure
```
WorkTimeTracker/
│
├── app/
│   ├── main.py
│   ├── ui.py
│   ├── db.py
│   ├── sessions.py
│   ├── exporter.py
│   ├── hmac_util.py
│   └── config.py
│
├── requirements.txt
├── README.md
├── LICENSE_MIT.txt
└── .gitignore
```

---

##  Notes
- Tested on **Windows 10/11**.
- Should also run on Linux/Mac with minor adjustments (Tkinter + SQLite are cross-platform).
- Excel export requires **Pandas** and **XlsxWriter**.

---

##  License
This project is licensed under the MIT License – see the [LICENSE_MIT.txt](LICENSE_MIT.txt) file for details.
