# Production Patterns for Agentic AI

This directory contains production-ready patterns for deploying AI agents in real-world scenarios. These patterns address common challenges that arise when moving from prototypes to production systems.

## Patterns Included

### 1. Retry Logic with Exponential Backoff
**File**: `retry_logic.py`

Handles transient failures from LLM APIs (rate limits, timeouts, network issues) with exponential backoff and jitter.

**When to use**: Any production agent making external API calls
**Key features**:
- Configurable retry attempts
- Exponential backoff with jitter
- Different strategies for different error types
- Circuit breaker pattern for fast-fail scenarios

### 2. Streaming Responses
**File**: `streaming_responses.py`

Implements real-time token streaming for better user experience, especially for long responses.

**When to use**: User-facing chatbots, customer support agents
**Key features**:
- Async streaming with Claude/OpenAI
- Progress indicators
- Graceful degradation if streaming unavailable
- Token counting for cost tracking

### 3. Cost Optimization
**File**: `cost_optimization.py`

Tiered model selection based on query complexity - use cheap models for simple tasks, expensive models only when needed.

**When to use**: High-volume applications with cost constraints
**Key features**:
- Complexity classifier
- Model routing logic
- Cost tracking per query
- Fallback strategies

### 4. Error Handling & Logging
**File**: `error_handling.py`

Production-grade exception handling, structured logging, and observability.

**When to use**: All production deployments
**Key features**:
- Structured logging (JSON format)
- Error categorization (transient vs permanent)
- Correlation IDs for distributed tracing
- Alerting integration patterns

### 5. Rate Limiting
**File**: `rate_limiting.py`

Client-side rate limiting to stay within API quotas and avoid throttling.

**When to use**: Applications with multiple concurrent users
**Key features**:
- Token bucket algorithm
- Per-user and global rate limits
- Queue management
- Graceful degradation under load

## Running Examples

Each pattern is standalone and can be run independently:

```bash
# Install dependencies
pip install -r requirements.txt

# Set API key
export ANTHROPIC_API_KEY=your_key_here

# Run individual examples
python retry_logic.py
python streaming_responses.py
python cost_optimization.py
python error_handling.py
python rate_limiting.py
```

## Integration with Your Agents

These patterns can be integrated with the main framework examples in `/langchain-integration`, `/huggingface-integration`, etc.

Example integration:
```python
from production_patterns.retry_logic import with_retry
from production_patterns.cost_optimization import CostOptimizedAgent

# Wrap your agent with retry logic
@with_retry(max_attempts=3)
def my_agent_query(prompt):
    return agent.invoke(prompt)

# Or use cost-optimized routing
optimizer = CostOptimizedAgent()
response = optimizer.query("What is 2+2?")  # Uses cheap model
response = optimizer.query("Explain quantum computing")  # Uses expensive model
```

## Production Checklist

Before deploying to production, ensure you've addressed:

- [ ] **Retry logic** for API failures
- [ ] **Streaming** for better UX (if user-facing)
- [ ] **Cost optimization** to avoid bill shock
- [ ] **Structured logging** for debugging
- [ ] **Rate limiting** to respect API quotas
- [ ] **Error monitoring** (Sentry, Datadog, etc.)
- [ ] **Performance metrics** (latency, throughput)
- [ ] **Security** (API key rotation, input validation)

## Common Pitfalls

1. **Not handling rate limits** → Use exponential backoff
2. **Blocking on long responses** → Implement streaming
3. **Using expensive models for everything** → Add complexity routing
4. **Poor logging** → Use structured logs with correlation IDs
5. **No circuit breaker** → Add fast-fail for degraded services

## Further Reading

- [Claude API Best Practices](https://docs.anthropic.com/claude/docs/best-practices)
- [MLOps Principles](https://ml-ops.org/)
- [Designing Data-Intensive Applications](https://dataintensive.net/)
