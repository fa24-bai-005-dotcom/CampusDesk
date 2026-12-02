# Student Management System

A beginner-friendly student management app built with Python Flask and SQLite.

## Requirements
- Python 3.10 or newer

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted folder in VS Code.
3. Open Terminal in VS Code.
4. Run:

```bash
py -m venv venv
venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
```

5. Open http://127.0.0.1:5000 in your browser.

If PowerShell blocks activation, you can skip activation and run:
```bash
py -m pip install -r requirements.txt
py app.py
```

The SQLite database file `students.db` is created automatically the first time the app runs.
