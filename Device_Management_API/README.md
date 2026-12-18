# Device Management API

A FastAPI application for managing devices and alerts in memory.

From this directory:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the endpoints. Run the tests with
`python -m pytest -q`. Data is lost when the application restarts.
