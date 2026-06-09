from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"status": "ok", "powered_by": "FastKeep"}

@app.get("/ping")
async def ping():
    return {"pong": True}
