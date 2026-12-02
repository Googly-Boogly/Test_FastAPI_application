"""FastAPI application entry point."""

from fastapi import FastAPI

from app.routers import tasks

app = FastAPI(title="Tasks API", version="1.0.0")
app.include_router(tasks.router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Report that the API process is up."""
    return {"status": "ok"}
