from fastapi import FastAPI

app = FastAPI(
    title="DAVE",
    description="Digital Assistant for Versatile Execution",
    version="0.1.0",
)


@app.get("/")
def root():
    return {
        "name": "DAVE",
        "full_name": "Digital Assistant for Versatile Execution",
        "status": "online",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
    }