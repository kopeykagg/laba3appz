from fastapi import FastAPI

from .api.endpoints import router as content_router

app = FastAPI(title="Content Library API", version="1.0.0")

app.include_router(content_router)

@app.get("/")
async def root():
    return {"message": "Welcome to Content Library API"}

