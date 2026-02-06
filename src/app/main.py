from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from .api.routes import router as api_router

app = FastAPI(title="Anomaly Chatbot")

app.include_router(api_router, prefix="/api")

UI_PATH = Path(__file__).parent / "ui" / "index.html"


@app.get("/")
def ui():
    return FileResponse(UI_PATH)
