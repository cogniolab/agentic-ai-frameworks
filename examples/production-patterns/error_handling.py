"""
Production-Grade Error Handling and Logging

This module demonstrates comprehensive error handling and structured logging for production AI agents.

Key Concepts:
1. Error categorization: Transient vs permanent errors
2. Structured logging: JSON format for easy parsing
3. Correlation IDs: Track requests across distributed systems
4. Context preservation: Include relevant debugging info
5. Alerting integration: Patterns for Sentry, Datadog, etc.
"""

import logging
import json
import uuid
import traceback
from datetime import datetime
from typing import Any, Dict, Optional, Callable
from functools import wraps
from anthropic import Anthropic, APIError, RateLimitError, APITimeoutError


# Error Categories
class ErrorCategory:
    TRANSIENT = "transient"  # Retry-able (rate limits, timeouts)
    PERMANENT = "permanent"  # Non-retry-able (invalid input, auth failures)
    UNKNOWN = "unknown"


def categorize_error(error: Exception) -> str:
    """Categorize error as transient, permanent, or unknown."""
    if isinstance(error, (RateLimitError, APITimeoutError, ConnectionError)):
        return ErrorCategory.TRANSIENT
    elif isinstance(error, (ValueError, KeyError, AttributeError)):
        return ErrorCategory.PERMANENT
    else:
        return ErrorCategory.UNKNOWN


class StructuredLogger:
    """Logger that outputs structured JSON logs."""

    def __init__(self, name: str, level: int = logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)

        # Remove existing handlers
        self.logger.handlers = []

        # Add JSON formatter
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        self.logger.addHandler(handler)

    def log(
        self,
        level: str,
        message: str,
        correlation_id: Optional[str] = None,
        **extra_fields
    ):
        """Log structured message with extra fields."""
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': level.upper(),
            'message': message,
            'correlation_id': correlation_id or 'unknown',
            **extra_fields
        }

        log_level = getattr(logging, level.upper(), logging.INFO)
        self.logger.log(log_level, json.dumps(log_data))

    def info(self, message: str, **kwargs):
        self.log('info', message, **kwargs)

    def warning(self, message: str, **kwargs):
        self.log('warning', message, **kwargs)

    def error(self, message: str, **kwargs):
        self.log('error', message, **kwargs)

    def debug(self, message: str, **kwargs):
        self.log('debug', message, **kwargs)


class JsonFormatter(logging.Formatter):
    """Custom formatter that outputs JSON."""

    def format(self, record):
        # If record.msg is already JSON string, return as-is
        try:
            return record.msg
        except:
            # Fallback to basic format
            return json.dumps({
                'timestamp': datetime.utcnow().isoformat(),
                'level': record.levelname,
                'message': record.getMessage()
            })


class CorrelationContext:
    """Context manager for correlation ID tracking."""

    _correlation_id: Optional[str] = None

    @classmethod
    def set(cls, correlation_id: str):
        cls._correlation_id = correlation_id

    @classmethod
    def get(cls) -> str:
        if cls._correlation_id is None:
            cls._correlation_id = str(uuid.uuid4())
        return cls._correlation_id

    @classmethod
    def clear(cls):
        cls._correlation_id = None


def with_error_handling(
    logger: Optional[StructuredLogger] = None,
    alert_on_error: bool = False,
    reraise: bool = True
):
    """
    Decorator that adds comprehensive error handling to functions.

    Args:
        logger: Optional structured logger
        alert_on_error: Whether to send alerts on errors
        reraise: Whether to re-raise exceptions after logging

    Example:
        @with_error_handling(logger=my_logger, alert_on_error=True)
        def my_function(x):
            return x / 0  # Will be caught, logged, and optionally alerted
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            correlation_id = CorrelationContext.get()
            start_time = datetime.utcnow()

            # Log function entry
            if logger:
                logger.info(
                    f"Entering {func.__name__}",
                    correlation_id=correlation_id,
                    function=func.__name__,
                    args_count=len(args),
                    kwargs_keys=list(kwargs.keys())
                )

            try:
                result = func(*args, **kwargs)

                # Log successful completion
                elapsed = (datetime.utcnow() - start_time).total_seconds()
                if logger:
                    logger.info(
                        f"Completed {func.__name__}",
                        correlation_id=correlation_id,
                        function=func.__name__,
                        duration_seconds=elapsed,
                        status="success"
                    )

                return result

            except Exception as e:
                elapsed = (datetime.utcnow() - start_time).total_seconds()
                error_category = categorize_error(e)

                # Log error with full context
                if logger:
                    logger.error(
                        f"Error in {func.__name__}: {str(e)}",
                        correlation_id=correlation_id,
                        function=func.__name__,
                        error_type=type(e).__name__,
                        error_category=error_category,
                        error_message=str(e),
                        duration_seconds=elapsed,
                        traceback=traceback.format_exc(),
                        status="error"
                    )

                # Send alert if configured
                if alert_on_error:
                    send_alert(
                        title=f"Error in {func.__name__}",
                        message=str(e),
                        severity="error",
                        correlation_id=correlation_id,
                        error_type=type(e).__name__
                    )

                # Re-raise or swallow exception
                if reraise:
                    raise

                return None

        return wrapper
    return decorator


def send_alert(
    title: str,
    message: str,
    severity: str = "error",
    correlation_id: Optional[str] = None,
    **extra_fields
):
    """
    Send alert to monitoring system (Sentry, Datadog, PagerDuty, etc.).

    In production, integrate with your actual alerting system.
    This is a placeholder that logs the alert.
    """
    alert_data = {
        'timestamp': datetime.utcnow().isoformat(),
        'title': title,
        'message': message,
        'severity': severity,
        'correlation_id': correlation_id or 'unknown',
        **extra_fields
    }

    # In production, replace with actual alerting integration:
    # - Sentry: sentry_sdk.capture_message(message)
    # - Datadog: statsd.event(title, message)
    # - PagerDuty: trigger_incident()
    # - Slack: webhook_post()

    print(f"\n🚨 ALERT: {json.dumps(alert_data, indent=2)}\n")


class RobustAgent:
    """AI agent with production-grade error handling."""

    def __init__(self, api_key: str, logger: Optional[StructuredLogger] = None):
        self.client = Anthropic(api_key=api_key)
        self.logger = logger or StructuredLogger(__name__)

    @with_error_handling(alert_on_error=True, reraise=False)
    def query(
        self,
        prompt: str,
        max_tokens: int = 1024,
        correlation_id: Optional[str] = None
    ) -> Optional[str]:
        """
        Query with comprehensive error handling.

        Returns:
            Response text, or None if error occurred
        """
        # Set correlation context
        if correlation_id:
            CorrelationContext.set(correlation_id)

        corr_id = CorrelationContext.get()

        # Log request
        self.logger.info(
            "Processing query",
            correlation_id=corr_id,
            prompt_length=len(prompt),
            max_tokens=max_tokens
        )

        try:
            # Make API call
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )

            result = response.content[0].text

            # Log success with metrics
            self.logger.info(
                "Query completed successfully",
                correlation_id=corr_id,
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                response_length=len(result)
            )

            return result

        except RateLimitError as e:
            self.logger.warning(
                "Rate limit exceeded - should retry",
                correlation_id=corr_id,
                error=str(e),
                error_category=ErrorCategory.TRANSIENT
            )
            raise

        except APITimeoutError as e:
            self.logger.warning(
                "API timeout - should retry",
                correlation_id=corr_id,
                error=str(e),
                error_category=ErrorCategory.TRANSIENT
            )
            raise

        except APIError as e:
            self.logger.error(
                "API error",
                correlation_id=corr_id,
                error=str(e),
                error_category=ErrorCategory.PERMANENT,
                status_code=getattr(e, 'status_code', None)
            )
            raise

        except Exception as e:
            self.logger.error(
                "Unexpected error",
                correlation_id=corr_id,
                error=str(e),
                error_type=type(e).__name__,
                error_category=ErrorCategory.UNKNOWN
            )
            raise

        finally:
            # Clear correlation context
            CorrelationContext.clear()


class ErrorRecoveryAgent:
    """Agent with automatic error recovery strategies."""

    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)
        self.logger = StructuredLogger(__name__)
        self.fallback_responses = {
            'greeting': "Hello! I'm currently experiencing technical difficulties. Please try again in a moment.",
            'error': "I apologize, but I encountered an error processing your request. Please try rephrasing your question.",
            'timeout': "Your request is taking longer than expected. Please try a simpler query or try again later."
        }

    def query_with_recovery(self, prompt: str, max_tokens: int = 1024) -> str:
        """
        Query with automatic error recovery and fallback responses.

        Returns:
            Response text (either from API or fallback)
        """
        correlation_id = str(uuid.uuid4())

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
                timeout=10.0  # 10 second timeout
            )

            return response.content[0].text

        except APITimeoutError:
            self.logger.warning(
                "Timeout - returning fallback response",
                correlation_id=correlation_id
            )
            return self.fallback_responses['timeout']

        except RateLimitError:
            self.logger.warning(
                "Rate limit - returning fallback response",
                correlation_id=correlation_id
            )
            return self.fallback_responses['error']

        except Exception as e:
            self.logger.error(
                f"Unexpected error: {str(e)}",
                correlation_id=correlation_id,
                error_type=type(e).__name__
            )
            return self.fallback_responses['error']


# Example Usage
if __name__ == "__main__":
    import os

    # Get API key from environment
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Please set ANTHROPIC_API_KEY environment variable")
        exit(1)

    print("=== Error Handling and Logging Examples ===\n")

    # Example 1: Structured logging
    print("1. Structured logging:\n")
    logger = StructuredLogger("example_agent")

    logger.info("Agent initialized", agent_version="1.0", model="claude-3-5-sonnet")
    logger.warning("High token usage detected", tokens_used=5000, limit=10000)
    logger.error("API call failed", error="Connection timeout", retry_attempt=1)

    # Example 2: Correlation ID tracking
    print("\n2. Correlation ID tracking:\n")
    agent = RobustAgent(api_key)

    correlation_id = str(uuid.uuid4())
    response = agent.query(
        "What is machine learning?",
        max_tokens=512,
        correlation_id=correlation_id
    )

    if response:
        print(f"Response: {response[:100]}...")

    # Example 3: Error recovery with fallback
    print("\n3. Error recovery with fallback responses:\n")
    recovery_agent = ErrorRecoveryAgent(api_key)

    # This will succeed
    response = recovery_agent.query_with_recovery("Hello!")
    print(f"Response: {response[:100]}...")

    # Example 4: Function decorator
    print("\n4. Function decorator for error handling:\n")

    @with_error_handling(logger=logger, alert_on_error=False, reraise=False)
    def risky_operation(x, y):
        """Function that might fail."""
        if y == 0:
            raise ValueError("Division by zero")
        return x / y

    result1 = risky_operation(10, 2)
    print(f"10 / 2 = {result1}")

    result2 = risky_operation(10, 0)
    print(f"10 / 0 = {result2}")  # Returns None due to error

    print("\n✓ Error handling patterns demonstrated successfully!")
