WorkTimeTracker - User Guide

Overview:
    This program automatically tracks working hours when the computer starts 
    and stops tracking when the computer shuts down.  
    You can also manually stop (Stop) and restart (Start) tracking at any time, 
    and export a monthly report to an Excel file.

---

1. Run the program manually:
   - Open:
     dist/WorkTimeTracker.exe

2. When the computer starts:
   - The program automatically starts a new session (Auto Start).
   - The start time is saved in the database.

3. When the computer shuts down or restarts:
   - The program automatically ends the current session (Auto Stop).

4. Taking a break:
   - Click "Stop" before leaving.
   - Click "Start" when you return.

5. Exporting a report:
   - Click "Export Excel".
   - The report will be saved in the folder: output/

6. Important files:
   - worktime.db = database
   - worktime_append_only.log = append-only security log
   - output/ = folder where Excel reports are saved

---

Run program automatically on system startup (recommended)

    Using Task Scheduler (more stable):

        1. Open "Task Scheduler" from the Windows Start menu.
        2. From the right panel, select "Create Task".
        3. In the "General" tab:
        - Name the task: WorkTimeTracker
        - Check "Run with highest privileges".
        4. In the "Triggers" tab:
        - Click "New".
        - Set "Begin the task" = At log on.
        - Choose "Any user" (or a specific user if needed).
        - Click OK.
        5. In the "Actions" tab:
        - Click "New".
        - Set "Action" = Start a program.
        - In "Program/script", browse and select:
            dist\WorkTimeTracker.exe
        - Click OK.
        6. In the "Conditions" and "Settings" tabs:
        - Leave the default options (recommended).
        7. Click OK to save the task.

Now the program will automatically start when the computer is turned on 
and will begin recording working time.  
When the computer shuts down or restarts, the session will be closed automatically.

---

Notes:
    - Do not delete or move: worktime.db or worktime_append_only.log.
    - Every Excel report includes a digital signature to verify integrity 
    (see the "Signature OK" column).
    - If you see "TAMPERED", it means the log was modified manually.