#!/usr/bin/env python3
"""
PyTorch RL Agent Example
Demonstrates actor-critic training for AI agents with Claude evaluation
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from anthropic import Anthropic
from typing import List, Dict, Tuple


class ActorCriticNetwork(nn.Module):
    """Simple actor-critic network for agent training"""

    def __init__(self, state_dim: int, action_dim: int, hidden_dim: int = 128):
        super(ActorCriticNetwork, self).__init__()

        # Shared feature extractor
        self.shared = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU()
        )

        # Actor head (policy)
        self.actor = nn.Sequential(
            nn.Linear(hidden_dim, action_dim),
            nn.Softmax(dim=-1)
        )

        # Critic head (value function)
        self.critic = nn.Linear(hidden_dim, 1)

    def forward(self, state):
        features = self.shared(state)
        action_probs = self.actor(features)
        state_value = self.critic(features)
        return action_probs, state_value


class AgentEnvironment:
    """
    Simulated environment for training agents
    In production, replace with real task environment
    """

    def __init__(self):
        self.state_dim = 10
        self.action_dim = 3  # 3 possible actions
        self.current_state = None
        self.reset()

    def reset(self):
        """Reset environment to initial state"""
        self.current_state = np.random.randn(self.state_dim)
        return self.current_state

    def step(self, action: int) -> Tuple[np.ndarray, float, bool]:
        """
        Take action and return (next_state, reward, done)

        In production, this would:
        - Execute agent action in real environment
        - Observe outcome
        - Calculate reward
        """
        # Simulate state transition
        noise = np.random.randn(self.state_dim) * 0.1
        self.current_state = self.current_state + noise

        # Simulate reward (in production, use real metrics)
        # Good actions get positive reward, bad actions get negative
        reward = np.random.randn() + (action * 0.5)

        # Episode ends randomly (in production, use real termination condition)
        done = np.random.random() < 0.1

        return self.current_state, reward, done


class ClaudeEvaluator:
    """Use Claude to evaluate agent actions (multi-perspective feedback)"""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        self.claude = Anthropic(api_key=api_key)

    def evaluate_action(self, state: np.ndarray, action: int, outcome: Dict) -> float:
        """
        Get Claude's evaluation of agent action

        In production (cognio-rlaf), this uses multiple critic perspectives:
        - Accuracy critic: "Is this action correct?"
        - Reasoning critic: "Can you explain the logic?"
        - Policy critic: "Does this follow guidelines?"
        - Impact critic: "What's the business outcome?"
        """

        prompt = f"""Evaluate this AI agent action:

State: {state.tolist()[:5]}... (first 5 dimensions)
Action taken: {action} (0=low risk, 1=medium, 2=high risk)
Immediate outcome: Reward={outcome['reward']:.2f}

Evaluate on scale 0-1:
- Was the action appropriate for the state?
- Did it achieve good immediate results?
- Would you recommend this action?

Respond with ONLY a number between 0 and 1 (e.g., "0.85" for good action, "0.3" for poor action).
"""

        try:
            response = self.claude.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=50,
                messages=[{"role": "user", "content": prompt}]
            )

            # Parse Claude's evaluation score
            score_text = response.content[0].text.strip()
            score = float(score_text)
            return np.clip(score, 0.0, 1.0)

        except Exception as e:
            print(f"Warning: Claude evaluation failed ({e}), using fallback")
            # Fallback to simple reward
            return 0.5


class AgentTrainer:
    """Train agent using actor-critic algorithm with Claude feedback"""

    def __init__(self):
        self.env = AgentEnvironment()
        self.network = ActorCriticNetwork(
            state_dim=self.env.state_dim,
            action_dim=self.env.action_dim
        )
        self.optimizer = optim.Adam(self.network.parameters(), lr=0.001)
        self.claude_evaluator = ClaudeEvaluator()

        self.gamma = 0.99  # Discount factor

    def select_action(self, state: np.ndarray) -> Tuple[int, torch.Tensor, torch.Tensor]:
        """Select action using current policy"""
        state_tensor = torch.FloatTensor(state).unsqueeze(0)

        with torch.no_grad():
            action_probs, state_value = self.network(state_tensor)

        # Sample action from probability distribution
        action_dist = torch.distributions.Categorical(action_probs)
        action = action_dist.sample()

        return action.item(), action_probs[0, action], state_value

    def train_step(self, use_claude_feedback: bool = False):
        """Single training episode"""
        state = self.env.reset()
        episode_reward = 0
        episode_steps = 0

        states, actions, rewards, values, log_probs = [], [], [], [], []

        # Collect episode trajectory
        done = False
        while not done and episode_steps < 100:
            # Select action
            action, action_prob, state_value = self.select_action(state)

            # Take action in environment
            next_state, reward, done = self.env.step(action)

            # Optionally get Claude's evaluation (multi-perspective feedback)
            if use_claude_feedback and episode_steps % 10 == 0:  # Every 10 steps
                claude_score = self.claude_evaluator.evaluate_action(
                    state, action, {"reward": reward}
                )
                # Blend environment reward with Claude feedback
                reward = 0.5 * reward + 0.5 * claude_score

            # Store experience
            states.append(state)
            actions.append(action)
            rewards.append(reward)
            values.append(state_value)
            log_probs.append(torch.log(action_prob))

            state = next_state
            episode_reward += reward
            episode_steps += 1

        # Compute returns and advantages
        returns = self._compute_returns(rewards)
        values_tensor = torch.cat(values)
        advantages = returns - values_tensor.detach()

        # Compute loss
        log_probs_tensor = torch.stack(log_probs)

        actor_loss = -(log_probs_tensor * advantages).mean()
        critic_loss = advantages.pow(2).mean()
        total_loss = actor_loss + 0.5 * critic_loss

        # Update network
        self.optimizer.zero_grad()
        total_loss.backward()
        self.optimizer.step()

        return episode_reward, episode_steps, actor_loss.item(), critic_loss.item()

    def _compute_returns(self, rewards: List[float]) -> torch.Tensor:
        """Compute discounted returns"""
        returns = []
        R = 0
        for reward in reversed(rewards):
            R = reward + self.gamma * R
            returns.insert(0, R)
        returns = torch.FloatTensor(returns)
        # Normalize
        returns = (returns - returns.mean()) / (returns.std() + 1e-8)
        return returns

    def train(self, num_episodes: int = 100, use_claude: bool = False):
        """Train agent for multiple episodes"""
        print(f"\n🔥 Training PyTorch RL Agent")
        print(f"Episodes: {num_episodes}")
        print(f"Claude feedback: {'Enabled' if use_claude else 'Disabled'}")
        print("=" * 60)

        for episode in range(num_episodes):
            episode_reward, steps, actor_loss, critic_loss = self.train_step(use_claude)

            if episode % 10 == 0:
                print(f"Episode {episode:3d} | "
                      f"Reward: {episode_reward:7.2f} | "
                      f"Steps: {steps:3d} | "
                      f"Actor Loss: {actor_loss:.4f} | "
                      f"Critic Loss: {critic_loss:.4f}")

        print("\n✅ Training complete!")


def run_example():
    """Run training example"""
    print("=" * 80)
    print("🔥 PyTorch RL Agent Training Demo")
    print("=" * 80)

    trainer = AgentTrainer()

    # Option 1: Train without Claude feedback (pure RL)
    print("\n[Option 1] Training with environment rewards only...")
    trainer.train(num_episodes=50, use_claude=False)

    # Option 2: Train with Claude feedback (multi-perspective RL)
    # Uncomment to enable (requires ANTHROPIC_API_KEY and incurs API costs)
    # print("\n[Option 2] Training with Claude multi-perspective feedback...")
    # trainer.train(num_episodes=50, use_claude=True)

    print("\n" + "=" * 80)
    print("ℹ️  Note: For production RL training with Claude feedback,")
    print("   see https://github.com/cogniolab/cognio-rlaf")
    print("=" * 80)


if __name__ == "__main__":
    # Check PyTorch
    print(f"PyTorch version: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")

    # Check for API key (optional for basic training)
    has_api_key = bool(os.getenv("ANTHROPIC_API_KEY"))
    print(f"Anthropic API key: {'✅ Set' if has_api_key else '⚠️  Not set (Claude feedback disabled)'}\n")

    run_example()
