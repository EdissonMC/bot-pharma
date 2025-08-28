"""
Centralized error handling for the Pharmacy Chatbot system.
Provides consistent error handling and logging across all components.
"""
import functools
from typing import Any, Callable
from config.config import Config

def handle_bot_errors(fallback_message: str = None):
    """
    Decorator for consistent error handling in bot methods.
    
    Args:
        fallback_message: Custom fallback message, uses Config default if None
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                # Log error for debugging (can be enhanced with proper logging)
                print(f"Error in {func.__name__}: {e}")
                
                # Return appropriate fallback message
                message = fallback_message or Config.FALLBACK_MESSAGE
                return message
        return wrapper
    return decorator

def handle_json_parsing_errors(func: Callable) -> Callable:
    """
    Specific decorator for JSON parsing operations.
    Returns structured error response for JSON failures.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print(f"JSON parsing error in {func.__name__}: {e}")
            # Return standard error structure for JSON responses
            return {
                "extracted_data": {},
                "conversation_state": "error",
                "next_suggested_action": "continue_conversation",
                "followup_trigger": None,
                "message": Config.JSON_ERROR_MESSAGE
            }
    return wrapper
