import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.database.connection import engine
from app.database.base import Base
from app.models import User, DiaryEntry  # noqa: F401 - ensure models are registered
from app.routers import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure database schema is created on startup
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"[!] Database startup notice: {e}")
    yield


app = FastAPI(
    title="MyDiary API",
    description="Modernized REST API for MyDiary personal diary application supporting React Native mobile app and Web client.",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# CORS Middleware
origins = settings.CORS_ORIGINS
if isinstance(origins, str):
    origins = [o.strip() for o in origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins else ["*"],
    allow_origin_regex=r"^https://.*\.vercel\.app$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handler for HTTPException ensuring compatibility with both detail and message
@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    message_text = exc.detail if isinstance(exc.detail, str) else "An error occurred"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "message": message_text
        },
        headers=getattr(exc, "headers", None)
    )


# Exception handler for Pydantic validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    first_msg = errors[0].get("msg", "Validation error") if errors else "Validation error"
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": errors,
            "message": first_msg
        }
    )


# Include API Routers via central api_router
app.include_router(api_router)


# Uploads directory mount for avatars & media
UPLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "public", "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")


@app.get("/health", tags=["Health"], summary="Health check endpoint")
def health_check():
    return {"status": "ok", "version": "2.0.0", "environment": settings.ENVIRONMENT}


# Frontend Hosting (Supports built React app in frontend/dist or fallback public/)
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
FRONTEND_DIST = os.path.join(ROOT_DIR, "frontend", "dist")
PUBLIC_DIR = os.path.join(ROOT_DIR, "public")

if os.path.isfile(os.path.join(FRONTEND_DIST, "index.html")):
    assets_dir = os.path.join(FRONTEND_DIST, "assets")
    if os.path.isdir(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="react_assets")

    @app.get("/{full_path:path}", tags=["Frontend"], include_in_schema=False)
    async def serve_react_spa(full_path: str):
        file_path = os.path.join(FRONTEND_DIST, full_path)
        if full_path and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))
elif os.path.isfile(os.path.join(PUBLIC_DIR, "index.html")):
    @app.get("/", tags=["Frontend"], include_in_schema=False)
    async def serve_index():
        return FileResponse(os.path.join(PUBLIC_DIR, "index.html"))

    @app.get("/dashboard", tags=["Frontend"], include_in_schema=False)
    async def serve_dashboard():
        dashboard_path = os.path.join(PUBLIC_DIR, "dashboard.html")
        if os.path.isfile(dashboard_path):
            return FileResponse(dashboard_path)
        return FileResponse(os.path.join(PUBLIC_DIR, "index.html"))

    app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=False), name="static")
else:
    @app.api_route("/", methods=["GET", "HEAD"], tags=["API Info"], include_in_schema=False)
    def api_root():
        return {
            "name": "MyDiary API",
            "version": "2.0.0",
            "docs": "/docs",
            "status": "healthy"
        }
