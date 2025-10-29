# Agentic AI Frameworks

**Simple, practical examples** showing how to integrate popular AI/ML frameworks with Claude's Anthropic SDK for building agentic solutions.

## Overview

This repository demonstrates integration patterns for:
- 🦜 **LangChain** - Agent orchestration and tool use
- 🤗 **Hugging Face** - Embeddings, NLP, and model fine-tuning
- 🔥 **PyTorch** - Reinforcement learning for agent training
- 🧮 **TensorFlow** - Alternative ML framework for agents

Each integration is a **standalone example** showing how to combine these frameworks with Claude for production agentic AI systems.

---

## Repository Structure

```
agentic-ai-frameworks/
├── langchain-integration/
│   ├── langchain_claude_agent.py      # LangChain + Claude agent orchestration
│   ├── requirements.txt
│   └── README.md
├── huggingface-integration/
│   ├── hf_embeddings_with_agents.py   # HF embeddings + Claude semantic search
│   ├── hf_sentiment_agent.py          # HF sentiment analysis in agent workflow
│   ├── requirements.txt
│   └── README.md
├── pytorch-integration/
│   ├── pytorch_rl_agent.py            # PyTorch RL for agent training
│   ├── requirements.txt
│   └── README.md
├── tensorflow-integration/
│   ├── tf_agent_training.py           # TensorFlow agent training
│   ├── requirements.txt
│   └── README.md
├── examples/
│   └── production-patterns/            # Production-ready patterns
│       ├── retry_logic.py              # Retry with exponential backoff
│       ├── streaming_responses.py      # Real-time streaming
│       ├── cost_optimization.py        # Model routing for cost savings
│       ├── error_handling.py           # Structured logging & errors
│       ├── rate_limiting.py            # Client-side rate limiting
│       ├── requirements.txt
│       └── README.md
└── README.md                           # This file
```

---

## Quick Start

### Prerequisites

```bash
# Install Python 3.10+
python --version

# Set up Anthropic API key
export ANTHROPIC_API_KEY="your-api-key-here"
```

### Installation

Each integration has its own `requirements.txt`:

```bash
# LangChain integration
cd langchain-integration
pip install -r requirements.txt
python langchain_claude_agent.py

# Hugging Face integration
cd huggingface-integration
pip install -r requirements.txt
python hf_embeddings_with_agents.py

# PyTorch integration
cd pytorch-integration
pip install -r requirements.txt
python pytorch_rl_agent.py

# TensorFlow integration
cd tensorflow-integration
pip install -r requirements.txt
python tf_agent_training.py
```

---

## Integration Examples

### 🦜 LangChain Integration

**What it shows**: Building a Claude-powered agent with LangChain's orchestration capabilities.

**Key features**:
- Multi-step reasoning with Claude
- Tool use (calculator, search, file operations)
- Memory management (conversation history)
- Error handling and retries

**Use case**: Customer support agent that can access knowledge bases, perform calculations, and maintain conversation context.

**Code**: [`langchain-integration/langchain_claude_agent.py`](./langchain-integration/langchain_claude_agent.py)

---

### 🤗 Hugging Face Integration

**What it shows**: Using Hugging Face models for embeddings and NLP tasks within agentic workflows.

**Key features**:
- Sentence transformers for semantic embeddings
- Integration with Claude for reasoning over embeddings
- Sentiment analysis in agent decision-making
- Vector similarity search

**Use case**: RAG (Retrieval-Augmented Generation) system using HF embeddings + Claude reasoning.

**Code**: [`huggingface-integration/hf_embeddings_with_agents.py`](./huggingface-integration/hf_embeddings_with_agents.py)

---

### 🔥 PyTorch Integration

**What it shows**: Training reinforcement learning agents with PyTorch.

**Key features**:
- Actor-critic architecture
- Policy gradient training
- Integration with Claude for evaluation
- Custom reward functions

**Use case**: Training agents to optimize for multiple objectives (accuracy + reasoning quality + compliance).

**Code**: [`pytorch-integration/pytorch_rl_agent.py`](./pytorch-integration/pytorch_rl_agent.py)

**Note**: For production RL training, see [cognio-rlaf](https://github.com/cogniolab/cognio-rlaf) framework.

---

### 🧮 TensorFlow Integration

**What it shows**: Alternative implementation using TensorFlow for agent training.

**Key features**:
- TF-Agents framework
- DQN (Deep Q-Network) for agent training
- Integration with Claude for evaluation
- Tensorboard visualization

**Use case**: Client environments that prefer TensorFlow ecosystem.

**Code**: [`tensorflow-integration/tf_agent_training.py`](./tensorflow-integration/tf_agent_training.py)

---

## Framework Comparison

| Framework | Best For | Integration Complexity | Learning Curve |
|-----------|----------|----------------------|----------------|
| **LangChain** | Agent orchestration, tool use | Low | Medium |
| **Hugging Face** | Embeddings, NLP, fine-tuning | Low | Low |
| **PyTorch** | Custom RL training, research | Medium | High |
| **TensorFlow** | Production ML, TF ecosystem | Medium | High |

**Recommendation**:
- Start with **LangChain** for quick agent prototypes
- Add **Hugging Face** for embeddings and NLP
- Use **PyTorch/TensorFlow** for custom training needs

---

## Production Patterns

Moving from prototype to production? Check out our **[Production Patterns](./examples/production-patterns/)** examples:

### 🔄 Retry Logic
Exponential backoff with jitter, circuit breaker pattern for handling API failures gracefully.

**Code**: [`retry_logic.py`](./examples/production-patterns/retry_logic.py)

### 📡 Streaming Responses
Real-time token streaming for better user experience, with progress indicators and graceful degradation.

**Code**: [`streaming_responses.py`](./examples/production-patterns/streaming_responses.py)

### 💰 Cost Optimization
Intelligent model routing based on query complexity - **40-60% cost savings** vs using expensive models for everything.

**Code**: [`cost_optimization.py`](./examples/production-patterns/cost_optimization.py)

### 🐛 Error Handling
Production-grade exception handling, structured logging (JSON format), correlation IDs for distributed tracing.

**Code**: [`error_handling.py`](./examples/production-patterns/error_handling.py)

### ⏱️ Rate Limiting
Client-side rate limiting with token bucket algorithm, per-user quotas, queue management for traffic spikes.

**Code**: [`rate_limiting.py`](./examples/production-patterns/rate_limiting.py)

**See full documentation**: [Production Patterns README](./examples/production-patterns/README.md)

---

## Additional Production Considerations

### Security
- Never hardcode API keys (use environment variables)
- Validate all user inputs before passing to LLMs
- Implement rate limiting for API calls
- Use [agent-security](https://github.com/cogniolab/agent-security) for production deployments

### Observability
- Log all agent interactions for debugging
- Track token usage and costs
- Monitor latency and error rates
- Use [agent-monitor](https://github.com/cogniolab/agent-monitor) for production monitoring

---

## Real-World Applications

### Customer Support (LangChain + Claude)
- Automated ticket triage and routing
- Knowledge base search and response generation
- Multi-turn conversation handling
- Escalation to human agents

### Document Analysis (Hugging Face + Claude)
- Semantic search over large document collections
- Multi-document summarization
- Entity extraction and classification
- Question answering

### Agent Training (PyTorch + Claude)
- Optimize agents for multiple objectives
- Learn from human feedback
- Continuous improvement loops
- A/B testing agent versions

---

## Related Projects

- **[cognio-rlaf](https://github.com/cogniolab/cognio-rlaf)** - Production RL framework for training AI agents
- **[hybrid-agent-framework](https://github.com/cogniolab/hybrid-agent-framework)** - OpenAI + Claude agent orchestration
- **[agent-monitor](https://github.com/cogniolab/agent-monitor)** - Observability for production agents
- **[agent-security](https://github.com/cogniolab/agent-security)** - Security framework for AI agents

---

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-integration`)
3. Add your integration example
4. Include README and requirements.txt
5. Test your code
6. Submit a pull request

---

## License

MIT License - feel free to use these patterns in your own projects.

---

## Questions or Issues?

Open an issue on GitHub or reach out to the maintainer.

**Built with ❤️ for the AI engineering community**


# Agentic AI Frameworks

A comprehensive collection of production-ready examples demonstrating how to build autonomous AI agents using Claude with popular ML frameworks.

## Features

- **LangChain Integration**: Build sophisticated agent chains with memory, tool use, and streaming
- **Hugging Face Models**: Leverage transformer-based models for specialized tasks
- **PyTorch & TensorFlow**: Custom model training and inference examples
- **Claude API**: Multi-turn conversations with function calling and structured outputs
- **Production Patterns**: Error handling, rate limiting, and monitoring

## Quick Start

### Prerequisites

```bash
pip install langchain anthropic huggingface-hub torch torchvision tensorflow
```

### Basic Agent Example

```python
from langchain.agents import initialize_agent, Tool
from langchain.chat_models import ChatAnthropic

tools = [
    Tool(
        name="Calculator",
        func=lambda x: str(eval(x)),
        description="Useful for math operations"
    )
]

agent = initialize_agent(tools, ChatAnthropic(), agent="zero-shot-react-description")
result = agent.run("What is 42 * 7?")
print(result)
```

## Repository Structure

```
examples/
├── langchain/           # Agent chains and workflows
├── huggingface/         # Model integration patterns
├── pytorch/             # Custom model training
├── tensorflow/          # TensorFlow implementations
└── utils/               # Shared utilities and helpers
```

## Key Examples

### 1. Conversational Agent with Tools
Multi-turn agent using Claude with real-time tool execution and memory persistence.

### 2. Document Analysis Pipeline
Process and analyze documents using LangChain + Claude with RAG patterns.

### 3. Model Fine-tuning Workflow
Train custom models with PyTorch/TensorFlow and integrate with agentic systems.

### 4. Streaming Responses
Real-time token streaming for low-latency agent responses.

## Best Practices

- **API Keys**: Use environment variables (`ANTHROPIC_API_KEY`)
- **Error Handling**: Implement exponential backoff for rate limits
- **Logging**: Enable structured logging for production debugging
- **Testing**: Use unit tests and mock Claude responses
- **Monitoring**: Track token usage and response latencies

## Configuration

Set environment variables:

```bash
export ANTHROPIC_API_KEY="your-key-here"
export HUGGINGFACE_HUB_TOKEN="your-token"
```

## Documentation

- [Claude API Docs](https://docs.anthropic.com)
- [LangChain Guide](https://python.langchain.com)
- [Hugging Face Hub](https://huggingface.co/docs)

## Contributing

Contributions welcome! Follow PEP 8 style guide and include tests with all examples.

## License

MIT License - See LICENSE file for details

## Support

For issues and questions, open a GitHub issue or check existing documentation.