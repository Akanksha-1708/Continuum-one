from fastapi import FastAPI

app = FastAPI(title="Continuum One")


@app.get("/health")
def health_check() -> dict[str, str]:
    """Report that the API process is responding."""
    return {"status": "ok"}
