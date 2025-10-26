# Contributing to agentic-ai-frameworks

Thank you for your interest in contributing! We welcome all contributions that help improve our agentic AI framework examples.

## Getting Started

1. **Fork & Clone**
   ```
   git clone https://github.com/your-username/agentic-ai-frameworks.git
   cd agentic-ai-frameworks
   ```

2. **Set Up Environment**
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. **Create a Feature Branch**
   ```
   git checkout -b feature/your-contribution
   ```

## Contribution Types

### Framework Examples
- Add new LangChain, Hugging Face, PyTorch, or TensorFlow integration examples
- Each example should include:
  - Clear docstrings explaining the use case
  - Error handling and input validation
  - Unit tests with >80% coverage
  - README with setup instructions

### Bug Fixes
- Include issue reference: `Fixes #123`
- Add test cases that reproduce the bug
- Update relevant documentation

### Documentation
- Keep examples concise and production-ready
- Include prerequisites and dependencies
- Add comments for non-obvious logic

## Code Standards

- **Python Style**: Follow PEP 8 with `black` formatter (line length: 100)
- **Imports**: Organize as stdlib, third-party, local
- **Type Hints**: Use for all function signatures
- **Docstrings**: Google-style format required
- **Tests**: Pytest required; run `pytest --cov`

## Example Contribution

```python
"""LangChain + Claude agent for data analysis."""
from typing import Any
from langchain.agents import Agent
from anthropic import Anthropic

def create_analysis_agent(data: list[dict]) -> Agent:
    """
    Creates an agentic workflow for data analysis.
    
    Args:
        data: List of dictionaries to analyze
        
    Returns:
        Configured Agent instance
        
    Raises:
        ValueError: If data is empty
    """
    if not data:
        raise ValueError("Data cannot be empty")
    
    client = Anthropic()
    # Implementation here
    return agent
```

## Pull Request Process

1. Update tests and documentation
2. Run `pytest`, `black .`, `flake8`
3. Push to your branch
4. Submit PR with description referencing any issues
5. Address review feedback promptly

## Commit Messages

Use conventional commits:
- `feat: add Claude integration example`
- `fix: handle streaming timeout`
- `docs: update setup instructions`
- `test: add agent tests`

## Reporting Issues

- Use issue templates when available
- Include Python version, dependency versions
- Provide minimal reproducible example
- Specify expected vs actual behavior

## Code of Conduct

We are committed to providing a welcoming, inclusive environment. All contributors must:
- Be respectful and professional
- Welcome diverse perspectives
- Report inappropriate behavior to maintainers

## Recognition

Contributors will be:
- Added to CONTRIBUTORS.md
- Acknowledged in release notes
- Credited in relevant examples

## Questions?

- Check existing issues and discussions
- Open a discussion for feature requests
- Email maintainers for sensitive matters

Thank you for contributing to agentic-ai-frameworks!