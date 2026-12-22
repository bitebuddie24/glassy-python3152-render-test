import sys
from fastapi import FastAPI

app = FastAPI(title="GlassY Python Compatibility Test")

@app.get("/")
def root():
    return {
        "message": "Docker deployment successful",
        "python_version": sys.version,
        "python_version_short": sys.version.split()[0]
    }

@app.get("/health")
def health():
    return {"status": "healthy"}
