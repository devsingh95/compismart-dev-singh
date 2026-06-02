"""
CompiSMART Backend — FastAPI Application Entry Point

A production-quality AI-powered social media video comparison platform.
Compares YouTube videos and Instagram Reels using RAG, transcript analysis,
vector search (ChromaDB), and Gemini 2.5 Flash.

Run with: python main.py
Or:       uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import os
import sys
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Add backend directory to path for module imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api.routes import router
from utils.helpers import setup_logging

# Load environment variables from .env file
load_dotenv()

# Configure logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    
    Startup:
    - Validate environment variables
    - Pre-load embedding model (warm cache)
    
    Shutdown:
    - Cleanup resources
    """
    # ── Startup ──
    logger.info("=" * 60)
    logger.info("  CompiSMART Backend Starting...")
    logger.info("=" * 60)
    
    # Check for Gemini API key
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key or gemini_key == "your_gemini_api_key_here":
        logger.warning(
            "⚠️  GEMINI_API_KEY not set or using placeholder. "
            "Chat functionality will not work until a valid key is provided."
        )
    else:
        logger.info("✅ GEMINI_API_KEY found")
    
    # Check for Apify key (optional)
    apify_key = os.getenv("APIFY_API_KEY")
    if apify_key and apify_key != "your_apify_api_key_here":
        logger.info("✅ APIFY_API_KEY found (Instagram scraping enabled)")
    else:
        logger.info("ℹ️  APIFY_API_KEY not set (using demo data for Instagram)")
    
    # Pre-load embedding model in background
    try:
        logger.info("Loading BGE embedding model (first-time download may take a moment)...")
        from rag.embeddings import get_embedding_model
        get_embedding_model()
        logger.info("✅ Embedding model loaded successfully")
    except Exception as e:
        logger.warning(f"⚠️  Embedding model pre-load failed: {e}")
    
    logger.info("=" * 60)
    logger.info("  CompiSMART Backend Ready!")
    logger.info(f"  API docs: http://localhost:{os.getenv('PORT', '8000')}/docs")
    logger.info("=" * 60)
    
    yield  # App runs here
    
    # ── Shutdown ──
    logger.info("CompiSMART Backend shutting down...")


# ─────────────────────────────────────────────
# FastAPI Application
# ─────────────────────────────────────────────
app = FastAPI(
    title="CompiSMART API",
    description=(
        "AI-powered social media video comparison platform. "
        "Compare YouTube videos and Instagram Reels using RAG, "
        "transcript analysis, and Gemini 2.5 Flash."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS Middleware ──
# Allow frontend (Vite dev server + production) to make requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",    # Vite dev server
        "http://localhost:3000",    # Alternative dev port
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "*",                        # Allow all in dev (restrict in production)
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register Routes ──
app.include_router(router)


# ─────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info",
    )
