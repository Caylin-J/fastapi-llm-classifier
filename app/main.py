from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(title="LLM Classifier", version="0.2.0")
app.include_router(router)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/live")
async def live():
    return {"status": "alive"}
