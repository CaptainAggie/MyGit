from fastapi import FastAPI
from .db import init_db
from .api import router as api_router

app = FastAPI(title="CPQ Service")
app.include_router(api_router)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok"}
