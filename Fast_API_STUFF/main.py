import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

load_dotenv()

engine = create_engine(
    URL.create(
        "mysql+pymysql",
        username=os.getenv("TIDB_USER"),
        password=os.getenv("TIDB_PASSWORD"),
        host=os.getenv("TIDB_HOST"),
        port=int(os.getenv("TIDB_PORT", "4000")),
        database=os.getenv("TIDB_DB_NAME"),
    ),
    connect_args={
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
        "ssl_ca": os.getenv("TIDB_CA_PATH"),
    },
    pool_recycle=300,
)

app = FastAPI()

@app.get("/")
def home():
    return {"message": "FastAPI is running"}

@app.get("/db-check")
def db_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"database": "connected"}
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))