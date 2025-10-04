import argparse
import getpass
from app.db import init_db
from app.ui import TrackerApp


def main():
    parser = argparse.ArgumentParser(description="Offline Work Time Tracker")
    parser.add_argument(
        "--employee",
        help="Employee code (e.g., 'EMP001 - Ahmad'). Defaults to Windows username.",
    )
    args = parser.parse_args()

    # Initialize the database
    init_db()

    # Determine employee code
    employee_code = args.employee or getpass.getuser()

    app = TrackerApp(employee_code)
    app.run()


if __name__ == "__main__":
    main()