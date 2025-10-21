# Hugging Face + Claude Integration

This example demonstrates **semantic search with RAG** using Hugging Face embeddings + Claude reasoning.

## What It Shows

✅ **Hugging Face Embeddings**: Uses `sentence-transformers` for semantic embeddings
✅ **Vector Similarity Search**: Cosine similarity for finding relevant documents
✅ **Claude Reasoning**: LLM synthesizes answers from retrieved context
✅ **RAG Pattern**: Retrieval-Augmented Generation for accurate responses

## Use Case

IT support knowledge base system that:
- Converts documents to embeddings using Hugging Face
- Performs semantic search (not keyword matching)
- Uses Claude to synthesize natural language responses
- Handles queries that don't match exact keywords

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
python hf_embeddings_with_agents.py
```

## Example Output

```
🔍 Searching knowledge base for: 'I can't remember my password'

📚 Found 3 relevant articles:
  1. Password Reset Procedure (similarity: 87.3%)
  2. Email Configuration (similarity: 42.1%)
  3. VPN Access Setup (similarity: 38.5%)

🤖 Generating response with Claude...

✅ Response:
Based on Article 1 (Password Reset Procedure), here's how to reset your password:

1. Navigate to Settings > Security
2. Click the 'Reset Password' button
3. Check your email for a reset link
4. Click the link and set a new password

Note: The reset link expires in 24 hours, so make sure to use it promptly.
```

## Architecture

```python
# Step 1: Create embeddings for knowledge base (one-time)
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
kb_embeddings = [embedding_model.encode(article) for article in kb]

# Step 2: For each user query, find similar articles
query_embedding = embedding_model.encode(user_query)
similarities = cosine_similarity(query_embedding, kb_embeddings)
top_k_articles = get_top_k(similarities, k=3)

# Step 3: Use Claude to generate response from context
response = claude.messages.create(
    model="claude-3-5-sonnet-20241022",
    messages=[{"role": "user", "content": build_prompt(query, top_k_articles)}]
)
```

## Why This Works

### Semantic Search > Keyword Matching
**User query**: "I can't remember my password"
**Keywords**: "can't", "remember", "password"
**Semantic match**: "Password Reset Procedure" (87% similarity)

Traditional keyword search might miss "password reset" because "reset" isn't in the query. Embeddings capture semantic meaning.

### Claude Reasoning > Template Responses
Instead of returning raw KB articles, Claude:
- Synthesizes information from multiple articles
- Personalizes the response to the user's query
- Adds helpful context and warnings
- Uses natural language

## Production Enhancements

### 1. Use a Vector Database
Replace in-memory embeddings with Pinecone, Weaviate, or Qdrant:

```python
from pinecone import Pinecone

pc = Pinecone(api_key="your-pinecone-key")
index = pc.Index("knowledge-base")

# Store embeddings
index.upsert(vectors=[(id, embedding, metadata) for id, embedding, metadata in kb])

# Search
results = index.query(vector=query_embedding, top_k=3, include_metadata=True)
```

### 2. Add Metadata Filtering
```python
# Filter by category, date, access level
results = index.query(
    vector=query_embedding,
    filter={"category": "IT Support", "access_level": "public"},
    top_k=3
)
```

### 3. Implement Reranking
```python
from sentence_transformers import CrossEncoder

# First pass: Vector search (fast but less precise)
candidates = semantic_search(query, top_k=20)

# Second pass: Rerank with cross-encoder (slow but precise)
reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
scores = reranker.predict([(query, doc) for doc in candidates])
top_k = sorted(zip(candidates, scores), key=lambda x: x[1], reverse=True)[:3]
```

### 4. Cache Embeddings
```python
import redis
import pickle

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def get_embedding(text):
    # Check cache
    cached = redis_client.get(text)
    if cached:
        return pickle.loads(cached)

    # Compute and cache
    embedding = embedding_model.encode(text)
    redis_client.set(text, pickle.dumps(embedding), ex=86400)  # 24h TTL
    return embedding
```

## Model Selection

### Embedding Models
| Model | Size | Speed | Quality | Use Case |
|-------|------|-------|---------|----------|
| `all-MiniLM-L6-v2` | 80 MB | Fast | Good | General purpose (this example) |
| `all-mpnet-base-v2` | 420 MB | Medium | Better | Higher accuracy needed |
| `instructor-large` | 1.3 GB | Slow | Best | Domain-specific instructions |

### When to Use Different Models
- **Speed > Quality**: `all-MiniLM-L6-v2` (real-time search)
- **Quality > Speed**: `all-mpnet-base-v2` (batch processing)
- **Domain-specific**: Fine-tune on your data

## Extending This Example

### Add Hybrid Search (Keyword + Semantic)
```python
from rank_bm25 import BM25Okapi

# BM25 for keyword search
bm25 = BM25Okapi(tokenized_docs)
keyword_scores = bm25.get_scores(tokenized_query)

# Combine with semantic scores
final_scores = 0.7 * semantic_scores + 0.3 * keyword_scores
```

### Add Conversation Memory
```python
conversation_history = []

def query_with_history(user_query):
    # Include conversation history in prompt
    context = "\n".join(conversation_history[-5:])  # Last 5 turns
    prompt = f"Previous conversation:\n{context}\n\nNew query: {user_query}"

    # ... rest of logic
    conversation_history.append(f"User: {user_query}\nAssistant: {response}")
```

### Add Source Citations
```python
response = claude.messages.create(
    model="claude-3-5-sonnet-20241022",
    messages=[{
        "role": "user",
        "content": f"{prompt}\n\nIMPORTANT: Cite sources using [KB_ID] notation."
    }]
)

# Example response: "To reset your password [KB001], navigate to Settings..."
```

## Key Learnings

1. **Embeddings capture semantic meaning** - "I forgot my password" matches "Password Reset Procedure"
2. **Claude excels at synthesis** - Better than templates at creating natural responses
3. **Cosine similarity is effective** - Simple but powerful for ranking relevance
4. **Top-k retrieval balances accuracy and cost** - 3-5 articles usually sufficient
5. **Production needs vector DB** - In-memory embeddings don't scale

## Related Examples

- **LangChain Integration**: [`../langchain-integration/`](../langchain-integration/) - Combine LangChain + HF embeddings
- **PyTorch Integration**: [`../pytorch-integration/`](../pytorch-integration/) - Train custom embedding models

---

**Next Steps**: Try replacing the knowledge base with your own documents!
