import os
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    model_config = ConfigDict(extra='ignore', env_file=".env", env_file_encoding='utf-8')

    # Original settings
    better_auth_secret: str = os.getenv("BETTER_AUTH_SECRET", "your-super-secret-jwt-key-here-make-it-long-and-random")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./todo_app.db")  # Default to SQLite

    # AI Agent settings
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
    better_auth_url: str = os.getenv("NEXT_PUBLIC_BETTER_AUTH_URL", "http://localhost:8000")
    agent_timeout: int = int(os.getenv("AGENT_TIMEOUT", "30"))  # Timeout in seconds
    max_tool_calls_per_request: int = int(os.getenv("MAX_TOOL_CALLS_PER_REQUEST", "10"))
    tool_execution_timeout: int = int(os.getenv("TOOL_EXECUTION_TIMEOUT", "30"))
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    jwt_expiration_minutes: int = int(os.getenv("JWT_EXPIRATION_MINUTES", "30"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    mcp_server_port: int = int(os.getenv("MCP_SERVER_PORT", "8080"))
    mcp_server_host: str = os.getenv("MCP_SERVER_HOST", "localhost")
    
    # Gemini API settings
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    ai_provider: str = os.getenv("AI_PROVIDER", "gemini")  # "openai" or "gemini"


settings = Settings()