"""
Cost Optimization Through Intelligent Model Routing

This module demonstrates how to reduce LLM costs by routing queries to appropriate models
based on complexity. Use cheap models for simple tasks, expensive models only when needed.

Key Strategies:
1. Complexity classification: Determine if query is simple or complex
2. Tiered model selection: Route to appropriate model tier
3. Cost tracking: Monitor spending per query type
4. Fallback logic: Escalate to more powerful model if needed

Typical Cost Savings: 40-60% reduction vs using expensive model for everything
"""

import re
from typing import Tuple, Dict, Optional
from dataclasses import dataclass
from anthropic import Anthropic


@dataclass
class ModelTier:
    """Configuration for a model tier."""
    name: str
    model_id: str
    input_cost_per_1m: float  # Cost per 1M input tokens
    output_cost_per_1m: float  # Cost per 1M output tokens
    max_tokens: int = 4096


# Define model tiers (prices as of 2024)
TIER_CHEAP = ModelTier(
    name="cheap",
    model_id="claude-3-haiku-20240307",
    input_cost_per_1m=0.25,
    output_cost_per_1m=1.25,
    max_tokens=4096
)

TIER_BALANCED = ModelTier(
    name="balanced",
    model_id="claude-3-5-sonnet-20241022",
    input_cost_per_1m=3.0,
    output_cost_per_1m=15.0,
    max_tokens=8192
)

TIER_POWERFUL = ModelTier(
    name="powerful",
    model_id="claude-3-opus-20240229",
    input_cost_per_1m=15.0,
    output_cost_per_1m=75.0,
    max_tokens=4096
)


class QueryComplexityClassifier:
    """Classifies query complexity to determine appropriate model tier."""

    # Simple query patterns
    SIMPLE_PATTERNS = [
        r'^what is \w+\??$',  # "what is X?"
        r'^define \w+$',  # "define X"
        r'^who is \w+\??$',  # "who is X?"
        r'^\d+\s*[\+\-\*/]\s*\d+\??$',  # Simple math
        r'^(yes|no)\s',  # Yes/no questions
        r'^(true|false)\s',  # True/false questions
    ]

    # Complex query indicators
    COMPLEX_INDICATORS = [
        'analyze', 'compare', 'evaluate', 'explain why', 'reasoning',
        'step by step', 'pros and cons', 'trade-offs', 'design',
        'architecture', 'strategy', 'plan', 'synthesize'
    ]

    @staticmethod
    def classify(query: str) -> str:
        """
        Classify query as 'simple', 'moderate', or 'complex'.

        Args:
            query: User query string

        Returns:
            Classification: 'simple', 'moderate', or 'complex'
        """
        query_lower = query.lower().strip()

        # Check if matches simple patterns
        for pattern in QueryComplexityClassifier.SIMPLE_PATTERNS:
            if re.match(pattern, query_lower, re.IGNORECASE):
                return 'simple'

        # Check for complex indicators
        complex_score = sum(1 for indicator in QueryComplexityClassifier.COMPLEX_INDICATORS
                          if indicator in query_lower)

        # Query length heuristic
        word_count = len(query.split())

        if complex_score >= 2 or word_count > 50:
            return 'complex'
        elif complex_score >= 1 or word_count > 20:
            return 'moderate'
        else:
            return 'simple'


class CostOptimizedAgent:
    """Agent that automatically routes queries to cost-optimal models."""

    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)
        self.classifier = QueryComplexityClassifier()

        # Metrics tracking
        self.queries_by_tier: Dict[str, int] = {'simple': 0, 'moderate': 0, 'complex': 0}
        self.cost_by_tier: Dict[str, float] = {'simple': 0.0, 'moderate': 0.0, 'complex': 0.0}
        self.total_cost = 0.0

    def _select_model(self, complexity: str) -> ModelTier:
        """Select appropriate model tier based on complexity."""
        if complexity == 'simple':
            return TIER_CHEAP
        elif complexity == 'moderate':
            return TIER_BALANCED
        else:  # complex
            return TIER_POWERFUL

    def _calculate_cost(self, tier: ModelTier, input_tokens: int, output_tokens: int) -> float:
        """Calculate cost for a query."""
        input_cost = (input_tokens / 1_000_000) * tier.input_cost_per_1m
        output_cost = (output_tokens / 1_000_000) * tier.output_cost_per_1m
        return input_cost + output_cost

    def query(
        self,
        prompt: str,
        max_tokens: int = 1024,
        override_tier: Optional[str] = None
    ) -> Tuple[str, Dict]:
        """
        Query with automatic model selection based on complexity.

        Args:
            prompt: User query
            max_tokens: Maximum tokens to generate
            override_tier: Optional manual tier selection ('cheap', 'balanced', 'powerful')

        Returns:
            Tuple of (response_text, metrics_dict)
        """
        # Classify complexity
        complexity = self.classifier.classify(prompt)

        # Select model tier
        if override_tier:
            tier_map = {
                'cheap': TIER_CHEAP,
                'balanced': TIER_BALANCED,
                'powerful': TIER_POWERFUL
            }
            tier = tier_map.get(override_tier, TIER_BALANCED)
        else:
            tier = self._select_model(complexity)

        print(f"[Routing] Complexity: {complexity} → Model: {tier.name} ({tier.model_id})")

        # Make API call
        response = self.client.messages.create(
            model=tier.model_id,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}]
        )

        # Calculate cost
        cost = self._calculate_cost(
            tier,
            response.usage.input_tokens,
            response.usage.output_tokens
        )

        # Update metrics
        self.queries_by_tier[complexity] += 1
        self.cost_by_tier[complexity] += cost
        self.total_cost += cost

        # Prepare metrics
        metrics = {
            'complexity': complexity,
            'model': tier.model_id,
            'input_tokens': response.usage.input_tokens,
            'output_tokens': response.usage.output_tokens,
            'cost': cost
        }

        print(f"[Cost] ${cost:.4f} (Input: {response.usage.input_tokens} tokens, Output: {response.usage.output_tokens} tokens)")

        return response.content[0].text, metrics

    def get_savings_report(self, baseline_tier: str = 'powerful') -> Dict:
        """
        Calculate cost savings vs using a single model for everything.

        Args:
            baseline_tier: Tier to compare against ('cheap', 'balanced', 'powerful')

        Returns:
            Savings report dictionary
        """
        tier_map = {
            'cheap': TIER_CHEAP,
            'balanced': TIER_BALANCED,
            'powerful': TIER_POWERFUL
        }
        baseline = tier_map[baseline_tier]

        # Estimate baseline cost (rough approximation assuming 100 input + 500 output tokens per query)
        total_queries = sum(self.queries_by_tier.values())
        estimated_baseline_cost = total_queries * self._calculate_cost(baseline, 100, 500)

        savings = estimated_baseline_cost - self.total_cost
        savings_percent = (savings / estimated_baseline_cost * 100) if estimated_baseline_cost > 0 else 0

        return {
            'actual_cost': self.total_cost,
            'baseline_cost': estimated_baseline_cost,
            'savings': savings,
            'savings_percent': savings_percent,
            'queries_by_tier': self.queries_by_tier.copy(),
            'cost_by_tier': self.cost_by_tier.copy()
        }


class AdaptiveAgent:
    """Agent that starts cheap and escalates to more powerful models if needed."""

    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)
        self.total_cost = 0.0

    def query_with_escalation(
        self,
        prompt: str,
        confidence_threshold: float = 0.7,
        max_tokens: int = 1024
    ) -> Tuple[str, Dict]:
        """
        Try cheap model first, escalate if confidence is low.

        Args:
            prompt: User query
            confidence_threshold: Minimum confidence to accept response
            max_tokens: Maximum tokens to generate

        Returns:
            Tuple of (response_text, metrics_dict)
        """
        tiers = [TIER_CHEAP, TIER_BALANCED, TIER_POWERFUL]
        attempts = []

        for tier in tiers:
            print(f"[Attempt] Trying {tier.name} model: {tier.model_id}")

            # Add instruction to self-assess confidence
            enhanced_prompt = f"""{prompt}

After your response, rate your confidence (0.0-1.0) that your answer is correct and complete."""

            response = self.client.messages.create(
                model=tier.model_id,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": enhanced_prompt}]
            )

            response_text = response.content[0].text

            # Calculate cost
            cost = self._calculate_cost(
                tier,
                response.usage.input_tokens,
                response.usage.output_tokens
            )
            self.total_cost += cost

            # Simple confidence extraction (in production, use more sophisticated parsing)
            confidence = 0.5  # Default if can't parse
            if 'confidence' in response_text.lower():
                # Look for numbers between 0 and 1
                import re
                matches = re.findall(r'0\.\d+|1\.0', response_text)
                if matches:
                    confidence = float(matches[-1])

            attempts.append({
                'tier': tier.name,
                'model': tier.model_id,
                'cost': cost,
                'confidence': confidence
            })

            print(f"[Result] Confidence: {confidence:.2f}, Cost: ${cost:.4f}")

            # If confidence meets threshold, return
            if confidence >= confidence_threshold or tier == TIER_POWERFUL:
                metrics = {
                    'final_tier': tier.name,
                    'attempts': attempts,
                    'total_cost': sum(a['cost'] for a in attempts)
                }
                return response_text, metrics

        # Should never reach here
        return response_text, {'attempts': attempts}

    def _calculate_cost(self, tier: ModelTier, input_tokens: int, output_tokens: int) -> float:
        """Calculate cost for a query."""
        input_cost = (input_tokens / 1_000_000) * tier.input_cost_per_1m
        output_cost = (output_tokens / 1_000_000) * tier.output_cost_per_1m
        return input_cost + output_cost


# Example Usage
if __name__ == "__main__":
    import os

    # Get API key from environment
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Please set ANTHROPIC_API_KEY environment variable")
        exit(1)

    print("=== Cost Optimization Examples ===\n")

    # Example 1: Automatic routing
    print("1. Automatic complexity-based routing:\n")
    agent = CostOptimizedAgent(api_key)

    queries = [
        "What is 2+2?",  # Simple
        "Explain how neural networks work.",  # Moderate
        "Compare and contrast reinforcement learning vs supervised learning, analyze trade-offs."  # Complex
    ]

    for query in queries:
        print(f"\nQuery: {query}")
        response, metrics = agent.query(query, max_tokens=512)
        print(f"Response: {response[:100]}...\n")

    # Show savings report
    print("\n=== Savings Report ===")
    report = agent.get_savings_report(baseline_tier='powerful')
    print(f"Actual cost: ${report['actual_cost']:.4f}")
    print(f"Cost if using Claude Opus for everything: ${report['baseline_cost']:.4f}")
    print(f"Savings: ${report['savings']:.4f} ({report['savings_percent']:.1f}%)")
    print(f"Queries by tier: {report['queries_by_tier']}")

    # Example 2: Adaptive escalation
    print("\n\n2. Adaptive escalation (start cheap, escalate if needed):\n")
    adaptive_agent = AdaptiveAgent(api_key)

    response, metrics = adaptive_agent.query_with_escalation(
        "What are the key differences between TCP and UDP?",
        confidence_threshold=0.8,
        max_tokens=512
    )

    print(f"\nFinal response: {response[:200]}...")
    print(f"\nAttempts made: {len(metrics['attempts'])}")
    print(f"Total cost: ${metrics['total_cost']:.4f}")
    for attempt in metrics['attempts']:
        print(f"  - {attempt['tier']}: confidence {attempt['confidence']:.2f}, cost ${attempt['cost']:.4f}")

    print("\n✓ Cost optimization patterns demonstrated successfully!")
