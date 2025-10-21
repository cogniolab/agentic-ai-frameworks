# LangChain + Claude Integration

This example demonstrates **agent orchestration** using LangChain with Claude's Anthropic SDK.

## What It Shows

✅ **Tool Use**: Agent can use calculator and knowledge search tools
✅ **Memory Management**: Maintains conversation context
✅ **Error Handling**: Graceful handling of tool failures
✅ **Multi-Step Reasoning**: Claude plans and executes multi-step workflows

## Use Case

IT support agent that can:
- Search knowledge base for solutions
- Perform calculations (e.g., "What's 15% of 250?")
- Maintain conversation history
- Escalate to humans when needed

## Installation

```bash
pip install -r requirements.txt
```

## Setup

Set your Anthropic API key:

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

## Usage

```bash
python langchain_claude_agent.py
```

## Example Output

```
[Query 1]: I forgot my password. How do I reset it?
──────────────────────────────────────────────────────────
[Response]: To reset your password:
1) Go to Settings > Security
2) Click 'Reset Password'
3) Check email for reset link

[Query 2]: What's 15% of 250?
──────────────────────────────────────────────────────────
[Response]: Result: 37.5
```

## Code Structure

```python
# Initialize Claude via LangChain
llm = ChatAnthropic(
    model="claude-3-5-sonnet-20241022",
    anthropic_api_key=api_key,
    temperature=0.7
)

# Define tools
tools = [
    Tool(name="Calculator", func=calculator_tool, ...),
    Tool(name="KnowledgeSearch", func=knowledge_search_tool, ...)
]

# Create agent with memory
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    memory=memory,
    verbose=True
)
```

## Production Considerations

### Replace Mock Knowledge Base
The current `knowledge_search_tool` uses a simple dictionary. In production, replace with:

```python
from langchain.vectorstores import Pinecone
from langchain.embeddings import HuggingFaceEmbeddings

def knowledge_search_tool(query: str) -> str:
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Pinecone.from_existing_index("knowledge-base", embeddings)
    docs = vectorstore.similarity_search(query, k=3)
    return docs[0].page_content
```

### Add Rate Limiting
```python
from langchain.callbacks import get_openai_callback

with get_openai_callback() as cb:
    response = agent_executor.invoke({"input": query})
    print(f"Tokens used: {cb.total_tokens}, Cost: ${cb.total_cost}")
```

### Implement Caching
```python
from langchain.cache import InMemoryCache
import langchain

langchain.llm_cache = InMemoryCache()
```

## Extending This Example

### Add More Tools
```python
# Web search tool
from langchain.tools import DuckDuckGoSearchRun
tools.append(DuckDuckGoSearchRun())

# File operations
from langchain.tools import FileManagementToolkit
tools.extend(FileManagementToolkit().get_tools())

# SQL database
from langchain.tools import QuerySQLDatabaseTool
tools.append(QuerySQLDatabaseTool(db=sql_database))
```

### Add Streaming Responses
```python
for chunk in agent_executor.stream({"input": query}):
    if "output" in chunk:
        print(chunk["output"], end="", flush=True)
```

### Add Human-in-the-Loop
```python
from langchain.agents import AgentExecutor
from langchain.tools import HumanInputTool

tools.append(HumanInputTool())

# Agent will ask for human input when needed
```

## Key Learnings

1. **LangChain simplifies agent orchestration** - No need to manually manage tool calls and context
2. **Claude excels at reasoning** - Better at multi-step planning than execution-focused models
3. **Memory is crucial** - ConversationBufferMemory maintains context across turns
4. **Verbose mode helps debugging** - Shows agent's reasoning process
5. **Error handling is essential** - Always use `handle_parsing_errors=True`

## Related Examples

- **Hugging Face Integration**: [`../huggingface-integration/`](../huggingface-integration/) - Use HF embeddings for knowledge search
- **Production Deployment**: See [multi-cloud-agent-deployment](https://github.com/cogniolab/multi-cloud-agent-deployment) for AWS/GCP/Azure deployment patterns

---

**Next Steps**: Try adding your own tools or integrating with a real vector database!
