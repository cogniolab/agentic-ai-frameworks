"""
Rate Limiting for API Quota Management

This module demonstrates client-side rate limiting to stay within API quotas
and avoid throttling from LLM providers.

Key Patterns:
1. Token bucket algorithm: Classic rate limiting approach
2. Per-user rate limits: Isolate users to prevent noisy neighbors
3. Queue management: Handle burst traffic gracefully
4. Graceful degradation: Provide feedback when rate limited

Prevents:
- API throttling (429 errors)
- Unexpected quota overages
- Service degradation during traffic spikes
"""

import time
import threading
from typing import Optional, Callable, Any
from dataclasses import dataclass
from datetime import datetime
from collections import defaultdict, deque
from anthropic import Anthropic


@dataclass
class RateLimitConfig:
    """Configuration for rate limiting."""
    requests_per_minute: int = 60
    burst_size: int = 10
    tokens_per_minute: int = 100_000


class TokenBucket:
    """
    Token bucket algorithm for rate limiting.

    Tokens are added at a steady rate (refill_rate).
    Each request consumes tokens (based on cost).
    If not enough tokens, request is rejected or queued.
    """

    def __init__(
        self,
        capacity: int,
        refill_rate: float,
        initial_tokens: Optional[int] = None
    ):
        """
        Args:
            capacity: Maximum tokens in bucket
            refill_rate: Tokens added per second
            initial_tokens: Starting tokens (default: full capacity)
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.tokens = initial_tokens if initial_tokens is not None else capacity
        self.last_refill = time.time()
        self.lock = threading.Lock()

    def _refill(self):
        """Refill tokens based on elapsed time."""
        now = time.time()
        elapsed = now - self.last_refill

        # Add tokens based on refill rate
        tokens_to_add = elapsed * self.refill_rate
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        self.last_refill = now

    def consume(self, tokens: int, wait: bool = False) -> bool:
        """
        Try to consume tokens from bucket.

        Args:
            tokens: Number of tokens to consume
            wait: If True, block until tokens available

        Returns:
            True if tokens consumed, False if insufficient tokens
        """
        with self.lock:
            self._refill()

            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            elif wait:
                # Calculate wait time
                deficit = tokens - self.tokens
                wait_time = deficit / self.refill_rate

                # Release lock while waiting
                self.lock.release()
                time.sleep(wait_time)
                self.lock.acquire()

                # Try again after waiting
                self._refill()
                if self.tokens >= tokens:
                    self.tokens -= tokens
                    return True

            return False

    def available_tokens(self) -> int:
        """Get current number of available tokens."""
        with self.lock:
            self._refill()
            return int(self.tokens)


class RateLimitedAgent:
    """AI agent with client-side rate limiting."""

    def __init__(
        self,
        api_key: str,
        config: RateLimitConfig = RateLimitConfig()
    ):
        self.client = Anthropic(api_key=api_key)
        self.config = config

        # Create token buckets for different limits
        self.request_bucket = TokenBucket(
            capacity=config.burst_size,
            refill_rate=config.requests_per_minute / 60.0  # per second
        )

        self.token_bucket = TokenBucket(
            capacity=config.tokens_per_minute,
            refill_rate=config.tokens_per_minute / 60.0  # per second
        )

        # Metrics
        self.total_requests = 0
        self.rate_limited_count = 0

    def query(
        self,
        prompt: str,
        max_tokens: int = 1024,
        wait_if_limited: bool = False
    ) -> Optional[str]:
        """
        Query with rate limiting.

        Args:
            prompt: User prompt
            max_tokens: Maximum tokens to generate
            wait_if_limited: If True, wait for capacity; if False, return None

        Returns:
            Response text, or None if rate limited
        """
        self.total_requests += 1

        # Estimate token cost (rough approximation)
        estimated_input_tokens = len(prompt) // 4  # ~4 chars per token
        estimated_total_tokens = estimated_input_tokens + max_tokens

        # Check request rate limit
        if not self.request_bucket.consume(1, wait=wait_if_limited):
            self.rate_limited_count += 1
            print(f"⚠ Rate limited: Too many requests ({self.config.requests_per_minute}/min)")
            return None

        # Check token rate limit
        if not self.token_bucket.consume(estimated_total_tokens, wait=wait_if_limited):
            self.rate_limited_count += 1
            print(f"⚠ Rate limited: Token quota exceeded ({self.config.tokens_per_minute}/min)")
            return None

        # Make API call
        response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}]
        )

        # Refund unused tokens (if we overestimated)
        actual_tokens = response.usage.input_tokens + response.usage.output_tokens
        overestimate = estimated_total_tokens - actual_tokens
        if overestimate > 0:
            self.token_bucket.tokens = min(
                self.token_bucket.capacity,
                self.token_bucket.tokens + overestimate
            )

        return response.content[0].text

    def get_rate_limit_status(self) -> dict:
        """Get current rate limit status."""
        return {
            'available_requests': self.request_bucket.available_tokens(),
            'request_capacity': self.request_bucket.capacity,
            'available_tokens': self.token_bucket.available_tokens(),
            'token_capacity': self.token_bucket.capacity,
            'total_requests': self.total_requests,
            'rate_limited_count': self.rate_limited_count
        }


class PerUserRateLimiter:
    """Rate limiter with per-user quotas."""

    def __init__(self, requests_per_user_per_minute: int = 10):
        self.requests_per_user_per_minute = requests_per_user_per_minute
        self.user_buckets = defaultdict(lambda: TokenBucket(
            capacity=requests_per_user_per_minute,
            refill_rate=requests_per_user_per_minute / 60.0
        ))

    def check_rate_limit(self, user_id: str, wait: bool = False) -> bool:
        """
        Check if user is within rate limit.

        Args:
            user_id: User identifier
            wait: If True, wait for capacity

        Returns:
            True if allowed, False if rate limited
        """
        bucket = self.user_buckets[user_id]
        return bucket.consume(1, wait=wait)

    def get_user_status(self, user_id: str) -> dict:
        """Get rate limit status for specific user."""
        bucket = self.user_buckets[user_id]
        return {
            'user_id': user_id,
            'available_requests': bucket.available_tokens(),
            'capacity': bucket.capacity
        }


class QueuedAgent:
    """Agent with request queue for handling traffic spikes."""

    def __init__(
        self,
        api_key: str,
        requests_per_minute: int = 60,
        max_queue_size: int = 100
    ):
        self.client = Anthropic(api_key=api_key)
        self.bucket = TokenBucket(
            capacity=requests_per_minute,
            refill_rate=requests_per_minute / 60.0
        )

        self.queue = deque(maxlen=max_queue_size)
        self.queue_lock = threading.Lock()
        self.results = {}
        self.worker_thread = threading.Thread(target=self._process_queue, daemon=True)
        self.worker_thread.start()

    def query_async(self, prompt: str, request_id: str, max_tokens: int = 1024):
        """
        Submit query to queue for async processing.

        Args:
            prompt: User prompt
            request_id: Unique request identifier
            max_tokens: Maximum tokens to generate
        """
        with self.queue_lock:
            if len(self.queue) >= self.queue.maxlen:
                raise Exception("Queue is full - please try again later")

            self.queue.append({
                'request_id': request_id,
                'prompt': prompt,
                'max_tokens': max_tokens,
                'timestamp': datetime.now()
            })

    def get_result(self, request_id: str, timeout: float = 30.0) -> Optional[str]:
        """
        Get result for a queued request.

        Args:
            request_id: Request identifier
            timeout: Maximum time to wait (seconds)

        Returns:
            Response text, or None if timeout
        """
        start = time.time()

        while time.time() - start < timeout:
            if request_id in self.results:
                result = self.results.pop(request_id)
                return result

            time.sleep(0.1)

        return None  # Timeout

    def _process_queue(self):
        """Background worker that processes queued requests."""
        while True:
            with self.queue_lock:
                if not self.queue:
                    time.sleep(0.1)
                    continue

                # Get next request
                request = self.queue.popleft()

            # Wait for rate limit capacity
            self.bucket.consume(1, wait=True)

            # Process request
            try:
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=request['max_tokens'],
                    messages=[{"role": "user", "content": request['prompt']}]
                )

                self.results[request['request_id']] = response.content[0].text

            except Exception as e:
                self.results[request['request_id']] = f"Error: {str(e)}"

    def get_queue_status(self) -> dict:
        """Get current queue status."""
        with self.queue_lock:
            return {
                'queue_length': len(self.queue),
                'queue_capacity': self.queue.maxlen,
                'pending_results': len(self.results)
            }


# Example Usage
if __name__ == "__main__":
    import os
    import uuid

    # Get API key from environment
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Please set ANTHROPIC_API_KEY environment variable")
        exit(1)

    print("=== Rate Limiting Examples ===\n")

    # Example 1: Basic rate limiting
    print("1. Basic rate limiting with token bucket:\n")

    config = RateLimitConfig(
        requests_per_minute=10,  # Very low for demonstration
        burst_size=3,
        tokens_per_minute=50_000
    )

    agent = RateLimitedAgent(api_key, config)

    # Try rapid-fire requests
    for i in range(5):
        result = agent.query("What is 2+2?", max_tokens=100)
        if result:
            print(f"Request {i+1}: Success")
        else:
            print(f"Request {i+1}: Rate limited")

        status = agent.get_rate_limit_status()
        print(f"  Available: {status['available_requests']} requests, {status['available_tokens']} tokens\n")

    # Example 2: Per-user rate limiting
    print("\n2. Per-user rate limiting:\n")

    per_user_limiter = PerUserRateLimiter(requests_per_user_per_minute=3)

    users = ['user1', 'user2', 'user3']
    for user in users:
        # Each user gets their own quota
        for i in range(4):
            allowed = per_user_limiter.check_rate_limit(user)
            status = per_user_limiter.get_user_status(user)
            print(f"{user} request {i+1}: {'✓ Allowed' if allowed else '✗ Limited'} "
                  f"(available: {status['available_requests']})")

    # Example 3: Queued processing
    print("\n3. Queued processing for traffic spikes:\n")

    queued_agent = QueuedAgent(api_key, requests_per_minute=10)

    # Submit multiple requests quickly
    request_ids = []
    for i in range(5):
        req_id = str(uuid.uuid4())
        queued_agent.query_async(f"What is {i+1} * 2?", req_id, max_tokens=100)
        request_ids.append(req_id)
        print(f"Queued request {i+1}")

    # Check queue status
    status = queued_agent.get_queue_status()
    print(f"\nQueue status: {status['queue_length']} queued, {status['pending_results']} pending")

    # Wait for results
    print("\nWaiting for results...")
    for req_id in request_ids:
        result = queued_agent.get_result(req_id, timeout=30.0)
        if result:
            print(f"✓ Result: {result[:50]}...")
        else:
            print("✗ Timeout")

    print("\n✓ Rate limiting patterns demonstrated successfully!")
