"""
Retry Logic with Exponential Backoff

This module demonstrates production-ready retry patterns for handling transient failures
when calling LLM APIs (rate limits, timeouts, network issues).

Key Concepts:
1. Exponential backoff: Wait longer between each retry (1s, 2s, 4s, 8s...)
2. Jitter: Add randomness to avoid thundering herd problem
3. Circuit breaker: Stop retrying if service is completely down
4. Different strategies for different error types
"""

import time
import random
from functools import wraps
from typing import Callable, Any, Type
from anthropic import Anthropic, RateLimitError, APITimeoutError, APIError


def exponential_backoff_with_jitter(attempt: int, base_delay: float = 1.0, max_delay: float = 60.0) -> float:
    """
    Calculate delay using exponential backoff with jitter.

    Args:
        attempt: Current retry attempt (0-indexed)
        base_delay: Initial delay in seconds
        max_delay: Maximum delay in seconds

    Returns:
        Delay in seconds with jitter applied
    """
    # Calculate exponential delay: base_delay * 2^attempt
    delay = min(base_delay * (2 ** attempt), max_delay)

    # Add jitter: random value between 0 and delay
    jittered_delay = delay * random.uniform(0.5, 1.0)

    return jittered_delay


def with_retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    retryable_errors: tuple = (RateLimitError, APITimeoutError),
    on_retry: Callable[[Exception, int], None] = None
):
    """
    Decorator that adds retry logic with exponential backoff to a function.

    Args:
        max_attempts: Maximum number of retry attempts
        base_delay: Initial delay between retries (seconds)
        max_delay: Maximum delay between retries (seconds)
        retryable_errors: Tuple of exception types that should trigger retry
        on_retry: Optional callback function(error, attempt) called on each retry

    Example:
        @with_retry(max_attempts=5)
        def call_claude(prompt):
            client = Anthropic()
            return client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None

            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)

                except retryable_errors as e:
                    last_exception = e

                    if attempt == max_attempts - 1:
                        # Last attempt failed, re-raise
                        raise

                    # Calculate delay and wait
                    delay = exponential_backoff_with_jitter(attempt, base_delay, max_delay)

                    # Call retry callback if provided
                    if on_retry:
                        on_retry(e, attempt + 1)
                    else:
                        print(f"Retry {attempt + 1}/{max_attempts} after {delay:.2f}s due to {type(e).__name__}")

                    time.sleep(delay)

                except Exception as e:
                    # Non-retryable error, fail immediately
                    print(f"Non-retryable error: {type(e).__name__}: {str(e)}")
                    raise

            # Should never reach here, but just in case
            raise last_exception

        return wrapper
    return decorator


class CircuitBreaker:
    """
    Circuit breaker pattern to prevent cascading failures.

    States:
    - CLOSED: Normal operation, requests pass through
    - OPEN: Service is down, fail fast without calling
    - HALF_OPEN: Test if service recovered

    Transitions:
    - CLOSED → OPEN: After failure_threshold consecutive failures
    - OPEN → HALF_OPEN: After recovery_timeout seconds
    - HALF_OPEN → CLOSED: After successful request
    - HALF_OPEN → OPEN: After any failure
    """

    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 60.0):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self.failure_count = 0
        self.last_failure_time = None
        self.state = self.CLOSED

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection."""

        # Check if we should transition from OPEN to HALF_OPEN
        if self.state == self.OPEN:
            if time.time() - self.last_failure_time >= self.recovery_timeout:
                print(f"Circuit breaker transitioning to HALF_OPEN (testing recovery)")
                self.state = self.HALF_OPEN
            else:
                raise Exception("Circuit breaker is OPEN - service unavailable")

        try:
            result = func(*args, **kwargs)

            # Success - reset failure count
            if self.state == self.HALF_OPEN:
                print(f"Circuit breaker transitioning to CLOSED (service recovered)")
                self.state = self.CLOSED

            self.failure_count = 0
            return result

        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()

            # Check if we should open the circuit
            if self.state == self.CLOSED and self.failure_count >= self.failure_threshold:
                print(f"Circuit breaker transitioning to OPEN (too many failures)")
                self.state = self.OPEN
            elif self.state == self.HALF_OPEN:
                print(f"Circuit breaker transitioning back to OPEN (recovery failed)")
                self.state = self.OPEN

            raise


# Example Usage
if __name__ == "__main__":
    import os

    # Get API key from environment
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Please set ANTHROPIC_API_KEY environment variable")
        exit(1)

    # Example 1: Simple retry decorator
    @with_retry(max_attempts=3)
    def call_claude_with_retry(prompt: str):
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    # Example 2: Custom retry callback
    def log_retry(error: Exception, attempt: int):
        print(f"[RETRY {attempt}] Error: {type(error).__name__}")

    @with_retry(max_attempts=5, base_delay=2.0, on_retry=log_retry)
    def call_claude_with_logging(prompt: str):
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    # Example 3: Circuit breaker
    circuit_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=30.0)

    def call_claude_with_circuit_breaker(prompt: str):
        def _call():
            client = Anthropic(api_key=api_key)
            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text

        return circuit_breaker.call(_call)

    # Test the patterns
    print("Testing retry logic patterns...\n")

    print("1. Simple retry:")
    try:
        result = call_claude_with_retry("What is 2+2?")
        print(f"Result: {result}\n")
    except Exception as e:
        print(f"Failed: {e}\n")

    print("2. Retry with custom logging:")
    try:
        result = call_claude_with_logging("Explain quantum computing in one sentence.")
        print(f"Result: {result}\n")
    except Exception as e:
        print(f"Failed: {e}\n")

    print("3. Circuit breaker:")
    try:
        result = call_claude_with_circuit_breaker("What is machine learning?")
        print(f"Result: {result}\n")
    except Exception as e:
        print(f"Failed: {e}\n")

    print("\nAll patterns demonstrated successfully!")
