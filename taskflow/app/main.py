from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.routers import auth, projects, tasks

Base.metadata.create_all(bind=engine)  # creates the tables on first run

app = FastAPI(title="TaskFlow API")

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")
