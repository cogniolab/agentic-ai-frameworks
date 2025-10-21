#!/usr/bin/env python3
"""
LangChain + Claude Agent Example
Demonstrates agent orchestration with tool use and memory management
"""

import os
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.memory import ConversationBufferMemory
from langchain_anthropic import ChatAnthropic
from langchain.tools import Tool
from langchain import hub
from langchain.schema import SystemMessage


# Initialize Claude with LangChain
def get_claude_llm():
    """Initialize Claude 3.5 Sonnet via LangChain"""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable not set")

    return ChatAnthropic(
        model="claude-3-5-sonnet-20241022",
        anthropic_api_key=api_key,
        temperature=0.7,
        max_tokens=1024
    )


# Define tools for the agent
def calculator_tool(expression: str) -> str:
    """Evaluate mathematical expressions"""
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"


def knowledge_search_tool(query: str) -> str:
    """Simulate knowledge base search (replace with actual vector DB)"""
    # In production, this would query a vector database
    knowledge_base = {
        "reset password": "To reset password: 1) Go to Settings > Security 2) Click 'Reset Password' 3) Check email for reset link",
        "vpn access": "VPN access requires: 1) Install Cisco AnyConnect 2) Use your corporate credentials 3) Connect to vpn.company.com",
        "email issues": "Common email fixes: 1) Clear cache 2) Check Outlook settings 3) Restart application"
    }

    # Simple keyword matching (replace with semantic search)
    for key, value in knowledge_base.items():
        if key.lower() in query.lower():
            return value

    return "No relevant information found in knowledge base."


def create_agent():
    """Create LangChain agent with Claude and tools"""

    # Initialize Claude LLM
    llm = get_claude_llm()

    # Define tools
    tools = [
        Tool(
            name="Calculator",
            func=calculator_tool,
            description="Useful for performing mathematical calculations. Input should be a valid mathematical expression like '2+2' or '10*5'."
        ),
        Tool(
            name="KnowledgeSearch",
            func=knowledge_search_tool,
            description="Search the knowledge base for IT support information. Input should be a query about IT issues like 'reset password' or 'vpn access'."
        )
    ]

    # Create system prompt
    system_message = SystemMessage(content="""You are a helpful IT support agent.

Your capabilities:
- Answer IT support questions using the knowledge base
- Perform calculations when needed
- Maintain context across the conversation
- Escalate to human agents when necessary

Guidelines:
- Always search the knowledge base first for IT questions
- Use the calculator for any math operations
- Be concise but thorough
- If you don't know something, say so and suggest escalation
""")

    # Get prompt template
    prompt = hub.pull("hwchase17/openai-tools-agent")

    # Create agent
    agent = create_tool_calling_agent(llm, tools, prompt)

    # Create agent executor with memory
    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True
    )

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=5
    )

    return agent_executor


def run_example():
    """Run example agent interactions"""
    print("🤖 LangChain + Claude Agent Demo\n")
    print("=" * 60)

    # Create agent
    agent = create_agent()

    # Example conversations
    queries = [
        "I forgot my password. How do I reset it?",
        "What's 15% of 250?",
        "I need VPN access but don't know how to set it up.",
        "Can you help me with email issues?"
    ]

    for i, query in enumerate(queries, 1):
        print(f"\n[Query {i}]: {query}")
        print("-" * 60)

        try:
            response = agent.invoke({"input": query})
            print(f"\n[Response]: {response['output']}\n")
        except Exception as e:
            print(f"Error: {e}\n")

    print("=" * 60)
    print("\n✅ Demo complete!")


if __name__ == "__main__":
    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ Error: ANTHROPIC_API_KEY environment variable not set")
        print("\nSet it with:")
        print("  export ANTHROPIC_API_KEY='your-api-key-here'")
        exit(1)

    run_example()
