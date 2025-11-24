from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.api.console.exception_console_api import ExceptionConsoleAPI
from app.services.exception.exception_handler import ExceptionHandler
from app.core.config import settings

def create_exception_console_app() -> FastAPI:
    """Create and configure FastAPI app for Exception Console"""
    app = FastAPI(
        title="Astra Agent - Exception Console API",
        description="API for managing and resolving exceptions",
        version="1.0.0"
    )
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    exception_handler = ExceptionHandler()
    exception_api = ExceptionConsoleAPI(exception_handler=exception_handler)
    app.include_router(exception_api.get_router())
    
    @app.get("/")
    async def root():
        return {
            "name": "Exception Console API",
            "version": "1.0.0",
            "docs": "/docs",
            "health": "/health"
        }
    
    @app.get("/health")
    async def health():
        return {"status": "healthy"}
    
    return app

def main():
    """Run the Exception Console API server"""
    app = create_exception_console_app()
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=settings.WEBHOOK_PORT + 1 if hasattr(settings, 'WEBHOOK_PORT') else 8001,
        log_level=settings.LOG_LEVEL.lower()
    )

if __name__ == "__main__":
    main()


