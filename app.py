from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from jobfeed.feed import load, search

app = FastAPI(title="Beep Job Feed API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

JOBS = load("data/jobs.json")


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None),
    q: str | None = Query(default=None),
    fresher_only: bool = Query(default=True),
):
    results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    return {"count": len(results), "jobs": results}


@app.get("/")
def serve_frontend():
    index_file = Path("index.html")
    if index_file.exists():
        return FileResponse(index_file)
    return {"status": "ok", "endpoint": "/jobs?city=Pune&q=analyst"}
