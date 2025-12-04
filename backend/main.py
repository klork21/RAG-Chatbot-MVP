from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routers import admin, auth, chat, embed, search, upload

app = FastAPI(title="RAG Chatbot MVP", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(upload.router)
app.include_router(embed.router)
app.include_router(search.router)
app.include_router(chat.router)
app.include_router(admin.router)


@app.get("/healthz", tags=["health"])
async def healthcheck() -> dict[str, str]:
    """Basic readiness probe."""
    return {"status": "ok"}
