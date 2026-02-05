"""
Centralized logging configuration for AI agent operations.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from ..config import settings


def setup_ai_agent_logging():
    """
    Set up centralized logging configuration for AI agent operations.
    """
    config = settings

    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Remove existing handlers to avoid duplicates
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s() - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.getLevelName(config.log_level.upper()))
    console_handler.setFormatter(simple_formatter)

    # File handler for general logs
    file_handler = RotatingFileHandler(
        logs_dir / "ai_agent.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(detailed_formatter)

    # File handler for error logs
    error_handler = RotatingFileHandler(
        logs_dir / "ai_agent_errors.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)

    # Add handlers to root logger
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(error_handler)

    # Set specific log levels for different modules
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with the specified name.

    Args:
        name: Name of the logger

    Returns:
        Logger: Configured logger instance
    """
    return logging.getLogger(name)


# Initialize logging when module is imported
setup_ai_agent_logging()


def initialize_logging():
    """
    Initialize logging configuration for AI agent operations.
    """
    setup_ai_agent_logging()