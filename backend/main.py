"""
FormReady - FastAPI Backend
https://formready.in

Main application entry point.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.config import settings
from backend.routers import images


# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description=f"{settings.APP_DESCRIPTION} - API for image processing",
    version=settings.APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Actual-Size-KB", "X-Width", "X-Height", "X-Format", "X-Quality", "X-Method", "X-Warning"]
)

# Include API routers
app.include_router(images.router, prefix="/api")

# Health check at root API level
@app.get("/api/health")
async def health():
    """Root health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }

# Serve static files (CSS, JS, assets)
frontend_path = PROJECT_ROOT / "frontend"

# Mount static directories
if (frontend_path / "css").exists():
    app.mount("/css", StaticFiles(directory=frontend_path / "css"), name="css")

if (frontend_path / "js").exists():
    app.mount("/js", StaticFiles(directory=frontend_path / "js"), name="js")

if (frontend_path / "assets").exists():
    app.mount("/assets", StaticFiles(directory=frontend_path / "assets"), name="assets")

# Serve index.html for all non-API routes (SPA support)
@app.get("/")
async def serve_index():
    """Serve the main HTML page."""
    return FileResponse(frontend_path / "index.html")

@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    """
    Catch-all route to serve index.html for SPA routing.
    Only catches paths that don't match API or static files.
    """
    # Check if the path points to a static file
    file_path = frontend_path / full_path
    if file_path.exists() and file_path.is_file():
        return FileResponse(file_path)
    
    # Otherwise serve index.html (SPA routing)
    return FileResponse(frontend_path / "index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
