from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
import sys
from pathlib import Path

# Force UTF-8 encoding for stdout/stderr to prevent UnicodeEncodeError on Windows
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from backend.database import connect_to_mongo, close_mongo_connection
from backend.routes import user, product, order, negotiation

# Create static directory if not exists
Path("backend/static/images").mkdir(parents=True, exist_ok=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app startup and shutdown"""
    connect_to_mongo()
    print("✓ Application started")
    yield
    close_mongo_connection()
    print("✓ Application shutdown")

app = FastAPI(
    title="FarmConnect API",
    description="Platform connecting farmers directly with buyers",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="backend/static"), name="static")

# Include routers
app.include_router(user.router)
app.include_router(product.router)
app.include_router(order.router)
app.include_router(negotiation.router)

@app.get("/", tags=["health"])
async def root():
    """Root endpoint - API health check"""
    return {
        "message": "FarmConnect API running",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }

@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
