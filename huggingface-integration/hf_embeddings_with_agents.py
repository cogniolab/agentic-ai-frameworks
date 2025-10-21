#!/usr/bin/env python3
"""
Hugging Face + Claude Agent Example
Demonstrates semantic search using HF embeddings + Claude reasoning
"""

import os
import numpy as np
from sentence_transformers import SentenceTransformer
from anthropic import Anthropic


# Sample knowledge base (in production, use a vector database)
KNOWLEDGE_BASE = [
    {
        "id": "KB001",
        "title": "Password Reset Procedure",
        "content": "To reset your password: 1) Navigate to Settings > Security 2) Click 'Reset Password' button 3) Check your email for a reset link 4) Click the link and set a new password. The link expires in 24 hours."
    },
    {
        "id": "KB002",
        "title": "VPN Access Setup",
        "content": "VPN access requires: 1) Install Cisco AnyConnect client from IT portal 2) Launch the application 3) Enter server address: vpn.company.com 4) Use your corporate credentials (same as email) 5) Click Connect. Contact IT if you see 'Certificate Error'."
    },
    {
        "id": "KB003",
        "title": "Email Configuration",
        "content": "Email setup instructions: 1) Open Outlook 2) Go to File > Add Account 3) Enter your email address 4) Use Exchange server: mail.company.com 5) Authentication: Use domain credentials. For mobile: Enable OAuth authentication."
    },
    {
        "id": "KB004",
        "title": "Printer Troubleshooting",
        "content": "Common printer issues: 1) Check if printer is online and connected 2) Clear print queue 3) Restart Print Spooler service 4) Update printer drivers from manufacturer website 5) Check network connectivity. For hardware issues, submit ticket to facilities."
    },
    {
        "id": "KB005",
        "title": "Software Installation Request",
        "content": "To request software installation: 1) Submit request via IT Service Portal 2) Provide business justification 3) Manager approval required for paid software 4) IT will review for security compliance 5) Installation takes 2-3 business days after approval."
    }
]


class HuggingFaceEmbeddingAgent:
    """Agent using Hugging Face embeddings for semantic search + Claude for reasoning"""

    def __init__(self):
        # Initialize Hugging Face embedding model
        print("Loading Hugging Face embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

        # Initialize Claude
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        self.claude = Anthropic(api_key=api_key)

        # Create embeddings for knowledge base
        print("Creating embeddings for knowledge base...")
        self.kb_embeddings = self._create_kb_embeddings()

    def _create_kb_embeddings(self):
        """Create embeddings for all knowledge base articles"""
        kb_embeddings = []
        for article in KNOWLEDGE_BASE:
            # Combine title and content for richer embeddings
            text = f"{article['title']}. {article['content']}"
            embedding = self.embedding_model.encode(text)
            kb_embeddings.append({
                "id": article["id"],
                "title": article["title"],
                "content": article["content"],
                "embedding": embedding
            })
        return kb_embeddings

    def semantic_search(self, query: str, top_k: int = 3):
        """Perform semantic search using HF embeddings"""
        # Encode query
        query_embedding = self.embedding_model.encode(query)

        # Calculate cosine similarity with all KB articles
        similarities = []
        for kb_item in self.kb_embeddings:
            similarity = np.dot(query_embedding, kb_item["embedding"]) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(kb_item["embedding"])
            )
            similarities.append({
                "id": kb_item["id"],
                "title": kb_item["title"],
                "content": kb_item["content"],
                "similarity": similarity
            })

        # Sort by similarity and return top k
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        return similarities[:top_k]

    def generate_response(self, query: str, context_articles: list):
        """Use Claude to generate response based on retrieved context"""
        # Build context from retrieved articles
        context = "\n\n".join([
            f"Article {i+1}: {article['title']}\n{article['content']}\nRelevance: {article['similarity']:.2%}"
            for i, article in enumerate(context_articles)
        ])

        # Create prompt for Claude
        prompt = f"""You are a helpful IT support agent. Use the following knowledge base articles to answer the user's question.

Knowledge Base Context:
{context}

User Question: {query}

Instructions:
- Base your answer on the provided knowledge base articles
- If the information is in the articles, provide a clear, step-by-step answer
- If the question is not covered by the articles, say so and suggest submitting a support ticket
- Be concise but thorough
- Reference the article number if helpful

Answer:"""

        # Call Claude
        response = self.claude.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text

    def query(self, user_query: str):
        """Main query method: semantic search + Claude reasoning"""
        print(f"\n🔍 Searching knowledge base for: '{user_query}'")

        # Step 1: Semantic search using HF embeddings
        relevant_articles = self.semantic_search(user_query, top_k=3)

        print(f"\n📚 Found {len(relevant_articles)} relevant articles:")
        for i, article in enumerate(relevant_articles, 1):
            print(f"  {i}. {article['title']} (similarity: {article['similarity']:.2%})")

        # Step 2: Generate response using Claude
        print(f"\n🤖 Generating response with Claude...")
        response = self.generate_response(user_query, relevant_articles)

        return {
            "query": user_query,
            "relevant_articles": relevant_articles,
            "response": response
        }


def run_example():
    """Run example queries"""
    print("=" * 80)
    print("🤗 Hugging Face Embeddings + Claude Agent Demo")
    print("=" * 80)

    # Initialize agent
    agent = HuggingFaceEmbeddingAgent()

    # Example queries
    queries = [
        "I can't remember my password",
        "How do I set up VPN on my laptop?",
        "Need help installing Adobe Photoshop",
        "My printer is not working"
    ]

    for query in queries:
        print("\n" + "=" * 80)
        result = agent.query(query)
        print(f"\n✅ Response:\n{result['response']}\n")

    print("=" * 80)
    print("\n✅ Demo complete!")


if __name__ == "__main__":
    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ Error: ANTHROPIC_API_KEY environment variable not set")
        print("\nSet it with:")
        print("  export ANTHROPIC_API_KEY='your-api-key-here'")
        exit(1)

    run_example()
