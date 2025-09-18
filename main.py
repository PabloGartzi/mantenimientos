# main.py

import uvicorn
from fastapi import FastAPI
from app.api import app as api_app

app = FastAPI()

app.mount("/", api_app)


if __name__ == "__main__":
    uvicorn.run("app.api:app", host="127.0.0.1", port=8000, reload=True)
