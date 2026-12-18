# Order Management API

A FastAPI application for managing items and orders in memory. An order's total
is calculated from the item price and quantity.

From this directory:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the endpoints. Run the tests with
`python -m pytest -q`. Data is lost when the application restarts.

The inspection reports and `ORIGINAL_MIXED_README.md` are historical training
material; they may contain outdated paths, line numbers, or server status.
`verify_endpoints.py` is a historical manual check and also requires `requests`.
