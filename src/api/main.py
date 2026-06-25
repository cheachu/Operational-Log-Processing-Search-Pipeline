import sys
import os
from fastapi import FastAPI

# Ensure root directory is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.api.routes import search

app = FastAPI(
    title="Operational Log Processing & Search Pipeline API",
    description="Hybrid Search Engine utilizing FastAPI, Elasticsearch, and FAISS.",
    version="1.0.0"
)

# Include Routers
app.include_router(search.router)

@app.get("/")
def root():
    return {
        "status": "online",
        "message": "Log Processing & Search API is active. Go to /docs for interactive testing."
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)