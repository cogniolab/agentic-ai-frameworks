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

## Production Considerations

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

### Cost Optimization
- Cache LLM responses when possible
- Use smaller models for simple tasks
- Batch API calls when feasible
- Implement intelligent prompt compression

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
