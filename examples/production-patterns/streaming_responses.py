"""
Streaming Responses for Real-Time User Experience

This module demonstrates how to implement streaming responses with LLMs for better UX.
Instead of waiting for the entire response, users see tokens appear in real-time.

Benefits:
1. Perceived latency: Users see progress immediately
2. Early cancellation: Can stop generation if response is off-track
3. Better for long responses: Avoid timeout on slow generations

Key Patterns:
- Async streaming with Claude
- Progress indicators
- Token counting for cost tracking
- Graceful degradation if streaming unavailable
"""

import asyncio
import time
from typing import AsyncIterator, Optional
from anthropic import Anthropic, AsyncAnthropic


class StreamingAgent:
    """Agent that streams responses token-by-token for better UX."""

    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022"):
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model
        self.total_tokens = 0
        self.total_cost = 0.0

    async def stream_response(
        self,
        prompt: str,
        max_tokens: int = 1024,
        on_token: Optional[callable] = None
    ) -> AsyncIterator[str]:
        """
        Stream response token by token.

        Args:
            prompt: User prompt
            max_tokens: Maximum tokens to generate
            on_token: Optional callback function(token) called for each token

        Yields:
            Individual tokens as they are generated
        """
        tokens_generated = 0
        start_time = time.time()

        async with self.client.messages.stream(
            model=self.model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}]
        ) as stream:
            async for text in stream.text_stream:
                tokens_generated += 1

                # Call callback if provided
                if on_token:
                    on_token(text)

                yield text

        # Get final message for metadata
        message = await stream.get_final_message()

        # Update metrics
        self.total_tokens += message.usage.input_tokens + message.usage.output_tokens

        # Calculate cost (approximate - using Claude 3.5 Sonnet pricing)
        input_cost = message.usage.input_tokens * 0.003 / 1000  # $3 per 1M tokens
        output_cost = message.usage.output_tokens * 0.015 / 1000  # $15 per 1M tokens
        query_cost = input_cost + output_cost
        self.total_cost += query_cost

        elapsed = time.time() - start_time
        print(f"\n[Metrics] Tokens: {message.usage.output_tokens}, Cost: ${query_cost:.4f}, Time: {elapsed:.2f}s")

    async def stream_with_progress(self, prompt: str, max_tokens: int = 1024) -> str:
        """
        Stream response with visual progress indicator.

        Returns:
            Complete response text
        """
        print(f"🤖 Generating response", end="", flush=True)

        full_response = ""
        token_count = 0

        async for token in self.stream_response(prompt, max_tokens):
            full_response += token
            token_count += 1

            # Show progress dot every 10 tokens
            if token_count % 10 == 0:
                print(".", end="", flush=True)

        print()  # New line after dots
        return full_response

    async def stream_to_console(self, prompt: str, max_tokens: int = 1024) -> str:
        """
        Stream response directly to console in real-time.

        Returns:
            Complete response text
        """
        print(f"🤖 Response:\n")

        full_response = ""

        async for token in self.stream_response(prompt, max_tokens):
            print(token, end="", flush=True)
            full_response += token

        print("\n")
        return full_response

    def get_metrics(self) -> dict:
        """Get usage metrics."""
        return {
            "total_tokens": self.total_tokens,
            "total_cost": self.total_cost
        }


class ChunkedStreamingAgent:
    """Agent that streams in larger chunks for better network efficiency."""

    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022", chunk_size: int = 50):
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model
        self.chunk_size = chunk_size  # Number of tokens per chunk

    async def stream_chunks(self, prompt: str, max_tokens: int = 1024) -> AsyncIterator[str]:
        """
        Stream response in chunks rather than individual tokens.
        Better for network efficiency when displaying in UI.

        Args:
            prompt: User prompt
            max_tokens: Maximum tokens to generate

        Yields:
            Chunks of text (multiple tokens)
        """
        chunk = ""
        token_count = 0

        async with self.client.messages.stream(
            model=self.model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}]
        ) as stream:
            async for text in stream.text_stream:
                chunk += text
                token_count += 1

                # Yield chunk when size reached or at sentence boundary
                if token_count >= self.chunk_size or text.endswith(('.', '!', '?', '\n')):
                    yield chunk
                    chunk = ""
                    token_count = 0

            # Yield any remaining text
            if chunk:
                yield chunk


class FallbackAgent:
    """Agent with graceful degradation if streaming fails."""

    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022"):
        self.streaming_client = AsyncAnthropic(api_key=api_key)
        self.sync_client = Anthropic(api_key=api_key)
        self.model = model

    async def query_with_fallback(self, prompt: str, max_tokens: int = 1024) -> str:
        """
        Try streaming first, fall back to non-streaming if it fails.

        Returns:
            Complete response text
        """
        try:
            # Try streaming
            print("Attempting streaming response...")
            full_response = ""

            async with self.streaming_client.messages.stream(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            ) as stream:
                async for text in stream.text_stream:
                    print(text, end="", flush=True)
                    full_response += text

            print("\n✓ Streaming successful")
            return full_response

        except Exception as e:
            print(f"\n⚠ Streaming failed: {e}")
            print("Falling back to non-streaming mode...")

            # Fall back to synchronous call
            response = self.sync_client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )

            result = response.content[0].text
            print(result)
            print("\n✓ Non-streaming fallback successful")
            return result


# Example Usage
async def main():
    import os

    # Get API key from environment
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Please set ANTHROPIC_API_KEY environment variable")
        return

    print("=== Streaming Response Examples ===\n")

    # Example 1: Stream to console
    print("1. Real-time streaming to console:")
    agent = StreamingAgent(api_key)
    await agent.stream_to_console("Explain how neural networks learn in 3 sentences.")

    # Example 2: Stream with progress dots
    print("\n2. Streaming with progress indicator:")
    response = await agent.stream_with_progress("What are the benefits of streaming vs non-streaming responses?")
    print(f"Full response length: {len(response)} characters")

    # Example 3: Custom token handler
    print("\n3. Streaming with custom token handler:")
    token_buffer = []

    def handle_token(token: str):
        token_buffer.append(token)
        # Custom logic - e.g., send to websocket, update UI, etc.

    full_text = ""
    async for token in agent.stream_response("Name 5 programming languages.", on_token=handle_token):
        full_text += token
        print(token, end="", flush=True)

    print(f"\n\nTokens captured: {len(token_buffer)}")

    # Example 4: Chunked streaming
    print("\n4. Chunked streaming (better for network efficiency):")
    chunked_agent = ChunkedStreamingAgent(api_key, chunk_size=20)

    async for chunk in chunked_agent.stream_chunks("Write a haiku about AI."):
        print(f"[Chunk] {chunk}")
        await asyncio.sleep(0.1)  # Simulate network delay

    # Example 5: Fallback pattern
    print("\n5. Fallback pattern (streaming with graceful degradation):")
    fallback_agent = FallbackAgent(api_key)
    result = await fallback_agent.query_with_fallback("What is quantum computing?")

    # Show metrics
    print("\n=== Session Metrics ===")
    metrics = agent.get_metrics()
    print(f"Total tokens: {metrics['total_tokens']}")
    print(f"Total cost: ${metrics['total_cost']:.4f}")

    print("\nAll streaming patterns demonstrated successfully!")


if __name__ == "__main__":
    asyncio.run(main())
