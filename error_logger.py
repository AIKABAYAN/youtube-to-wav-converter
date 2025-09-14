"""
Centralized error logging module for the YouTube to WAV converter application.
This module provides comprehensive error logging functionality for all components.
"""

import os
import sys
import traceback
import logging
from datetime import datetime
from functools import wraps

# Create logs directory if it doesn't exist
LOGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(LOGS_DIR, "app.log")),
        logging.StreamHandler(sys.stdout)  # Also log to console
    ]
)

# Handle encoding issues on Windows
if sys.platform == "win32":
    import io
    # Fix encoding for stdout
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding='utf-8')

# Create logger instance
logger = logging.getLogger("YouTubeToWAV")

def log_error(error, context="", extra_info=None):
    """
    Log an error with comprehensive information.
    
    Args:
        error: The exception object
        context: String describing where the error occurred
        extra_info: Dictionary with additional context information
    """
    # Format the error message
    error_msg = f"ERROR in {context}: {str(error)}"
    
    # Log the error
    logger.error(error_msg)
    
    # Log the traceback
    logger.error("Traceback:", exc_info=True)
    
    # Log extra information if provided
    if extra_info:
        logger.error("Additional context:")
        for key, value in extra_info.items():
            logger.error(f"  {key}: {value}")

def log_exception(func):
    """
    Decorator to automatically log exceptions in functions.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            # Get function name for context
            context = f"{func.__module__}.{func.__name__}"
            
            # Log the exception
            log_error(e, context=context)
            
            # Re-raise the exception
            raise
    return wrapper

def log_info(message):
    """
    Log informational messages.
    
    Args:
        message: The message to log
    """
    logger.info(message)

def log_warning(message):
    """
    Log warning messages.
    
    Args:
        message: The message to log
    """
    logger.warning(message)

def log_debug(message):
    """
    Log debug messages.
    
    Args:
        message: The message to log
    """
    logger.debug(message)

def get_log_file_path():
    """
    Get the path to the current log file.
    
    Returns:
        str: Path to the log file
    """
    return os.path.join(LOGS_DIR, "app.log")

def get_recent_errors(count=10):
    """
    Get the most recent errors from the log file.
    
    Args:
        count: Number of recent errors to retrieve
        
    Returns:
        list: List of recent error entries
    """
    log_file = get_log_file_path()
    errors = []
    
    try:
        # Use utf-8 encoding with error handling to prevent UnicodeEncodeError
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            
        # Look for ERROR entries from the end of the file
        for line in reversed(lines):
            if "ERROR" in line:
                errors.append(line.strip())
                if len(errors) >= count:
                    break
                    
        # Return in chronological order
        return list(reversed(errors))
    except Exception as e:
        logger.error(f"Failed to read log file: {e}")
        return []

# Example usage:
if __name__ == "__main__":
    # Test the error logger
    log_info("Error logger initialized")
    
    try:
        # Simulate an error
        raise ValueError("This is a test error")
    except Exception as e:
        log_error(e, context="Test script", extra_info={"test": "value"})