import sys
import os
# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import tasks
from src.api.routes.auth import router as auth_router
from src.api.routes.ai_chat import router as ai_chat_router
from src.api.chat_endpoint import router as chat_router
from src.database.engine import create_db_and_tables, engine
from src.agents.logging_config import initialize_logging
import uvicorn

# Create FastAPI app
app = FastAPI(
    title="Todo Task API",
    description="API for managing user tasks in the Todo Full-Stack Web Application",
    version="1.0.0"
)

# Add CORS middleware for security
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
    "https://todo-full-stack-web-app-pi.vercel.app",
]

# Add FRONTEND_URL from environment if available
frontend_url = os.getenv("FRONTEND_URL")
if frontend_url:
    origins.append(frontend_url)

# Allow all origins for local development to avoid issues with Minikube dynamic ports
# origins = ["*"] 

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Forcing all origins for local debugging
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Todo Task API",
        "health": "/health",
        "docs": "/docs",
        "status": "online"
    }


@app.on_event("startup")
def on_startup():
    """Create database tables on startup"""
    create_db_and_tables()
    # Initialize logging for AI agent operations
    initialize_logging()

# Include API routes
app.include_router(tasks.router, prefix="/api", tags=["tasks"])
app.include_router(auth_router, prefix="/api", tags=["authentication"])
app.include_router(ai_chat_router, prefix="/api", tags=["ai-chat"])
app.include_router(chat_router, prefix="/api", tags=["chat"])  # Our new chat router

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)