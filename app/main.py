from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.api import review


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🤖 AI Code Review Bot starting...")
    yield
    print("🛑 Shutting down...")


app = FastAPI(
    title="AI Code Review Bot",
    description="Agentic AI code reviewer using LangChain + FastAPI",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(review.router, prefix="/api/v1", tags=["Review"])

from fastapi.responses import FileResponse

@app.get("/")
async def serve_frontend():
    return FileResponse("frontend/index.html")
