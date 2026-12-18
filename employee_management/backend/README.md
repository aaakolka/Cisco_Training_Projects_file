# Employee Management API

Install dependencies from this directory:

```powershell
python -m pip install -r requirements.txt
```

The backend creates `employees.sqlite3` next to `main.py` when it starts.
It requires no database server or password. The new database starts empty;
existing MySQL data is not transferred or modified. The SQLite database is
local and ignored by Git.

Start the API from this directory:

```powershell
python -m uvicorn main:app --reload
```

Run the API tests with `python -m pytest -q`.
