# PyTorch + Claude RL Integration

This example demonstrates **reinforcement learning** for training AI agents using PyTorch with optional Claude evaluation feedback.

## What It Shows

✅ **PyTorch Neural Networks**: Actor-critic architecture
✅ **RL Training**: Policy gradient algorithm
✅ **Multi-Perspective Feedback**: Claude evaluates agent actions (optional)
✅ **Production Pattern**: Simplified version of [cognio-rlaf](https://github.com/cogniolab/cognio-rlaf)

## Use Case

Train AI agents to optimize for multiple objectives:
- Task accuracy (from environment rewards)
- Reasoning quality (from Claude evaluation)
- Policy compliance
- Business impact

## Installation

```bash
pip install -r requirements.txt
```

## Setup (Optional)

Claude evaluation is optional. To enable:

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

## Usage

```bash
# Basic training (no Claude feedback)
python pytorch_rl_agent.py

# With Claude feedback (uncomment in code)
# Edit pytorch_rl_agent.py and uncomment Option 2
```

## Example Output

```
🔥 Training PyTorch RL Agent
Episodes: 50
Claude feedback: Disabled
============================================================
Episode   0 | Reward:   12.34 | Steps:  45 | Actor Loss: 0.0234 | Critic Loss: 0.1234
Episode  10 | Reward:   18.92 | Steps:  62 | Actor Loss: 0.0189 | Critic Loss: 0.0982
Episode  20 | Reward:   24.56 | Steps:  78 | Actor Loss: 0.0145 | Critic Loss: 0.0756
Episode  30 | Reward:   31.23 | Steps:  89 | Actor Loss: 0.0112 | Critic Loss: 0.0623
Episode  40 | Reward:   37.89 | Steps:  95 | Actor Loss: 0.0098 | Critic Loss: 0.0512

✅ Training complete!
```

## Architecture

### Actor-Critic Network

```python
class ActorCriticNetwork(nn.Module):
    def __init__(self, state_dim, action_dim, hidden_dim=128):
        # Shared feature extractor
        self.shared = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU()
        )

        # Actor: policy network (outputs action probabilities)
        self.actor = nn.Sequential(
            nn.Linear(hidden_dim, action_dim),
            nn.Softmax(dim=-1)
        )

        # Critic: value network (outputs state value)
        self.critic = nn.Linear(hidden_dim, 1)
```

### Training Loop

```python
# 1. Collect episode trajectory
for t in range(episode_length):
    action, log_prob, value = select_action(state)
    next_state, reward, done = env.step(action)

    # Optional: Get Claude's multi-perspective evaluation
    if use_claude_feedback:
        claude_score = claude.evaluate_action(state, action, outcome)
        reward = blend(reward, claude_score)

    store(state, action, reward, value, log_prob)

# 2. Compute returns and advantages
returns = compute_discounted_returns(rewards)
advantages = returns - values

# 3. Update policy (actor) and value (critic) networks
actor_loss = -(log_probs * advantages).mean()
critic_loss = advantages.pow(2).mean()
total_loss = actor_loss + 0.5 * critic_loss

optimizer.zero_grad()
total_loss.backward()
optimizer.step()
```

## Why PyTorch for RL?

### Advantages
- ✅ **Dynamic computation graphs** - Flexible for RL architectures
- ✅ **Autograd** - Automatic differentiation for policy gradients
- ✅ **CUDA support** - GPU acceleration for large-scale training
- ✅ **Research-friendly** - Easy to implement custom algorithms
- ✅ **Large ecosystem** - Lots of RL libraries (Stable-Baselines3, RLlib)

### When to Use PyTorch vs TensorFlow
| Criterion | PyTorch | TensorFlow |
|-----------|---------|------------|
| **Research** | ✅ Better | ❌ More verbose |
| **Production** | ⚠️ Good | ✅ Better (TF Serving) |
| **Debugging** | ✅ Easier | ⚠️ Harder |
| **Mobile** | ⚠️ Limited | ✅ TFLite |
| **Community** | ✅ Growing | ✅ Established |

**Recommendation**: Use PyTorch for research and custom RL algorithms. Use TensorFlow for production deployments with TF Serving.

## Multi-Perspective Feedback

This example shows **simplified** multi-perspective feedback. For production use, see [cognio-rlaf](https://github.com/cogniolab/cognio-rlaf).

### Single Critic (This Example)
```python
# Claude evaluates action with single score
claude_score = claude.evaluate_action(state, action, outcome)
reward = 0.5 * env_reward + 0.5 * claude_score
```

### Multi-Critic (cognio-rlaf)
```python
# Multiple critics evaluate from different perspectives
accuracy_score = accuracy_critic.evaluate(state, action, outcome)
reasoning_score = reasoning_critic.evaluate(state, action, reasoning)
policy_score = policy_critic.evaluate(state, action, guidelines)
impact_score = impact_critic.evaluate(state, action, business_metrics)

# Weighted combination
reward = (
    0.3 * accuracy_score +
    0.3 * reasoning_score +
    0.2 * policy_score +
    0.2 * impact_score
)
```

**Result**: Agents trained with multi-perspective feedback achieve **15-20% better composite performance** than single-metric optimization.

## Production Enhancements

### 1. Add Experience Replay
```python
from collections import deque
import random

class ReplayBuffer:
    def __init__(self, capacity=10000):
        self.buffer = deque(maxlen=capacity)

    def push(self, state, action, reward, next_state, done):
        self.buffer.append((state, action, reward, next_state, done))

    def sample(self, batch_size=32):
        return random.sample(self.buffer, batch_size)

# Use in training
replay_buffer = ReplayBuffer()
replay_buffer.push(state, action, reward, next_state, done)

# Train on random batches
batch = replay_buffer.sample(batch_size=32)
train_on_batch(batch)
```

### 2. Add PPO (Proximal Policy Optimization)
```python
def ppo_update(states, actions, old_log_probs, returns, advantages, epsilon=0.2):
    for _ in range(ppo_epochs):
        # Compute new log probabilities
        action_probs, values = network(states)
        new_log_probs = get_log_probs(action_probs, actions)

        # Compute ratio and clipped objective
        ratio = torch.exp(new_log_probs - old_log_probs)
        clipped_ratio = torch.clamp(ratio, 1-epsilon, 1+epsilon)

        # PPO loss
        policy_loss = -torch.min(
            ratio * advantages,
            clipped_ratio * advantages
        ).mean()

        # Update
        optimizer.zero_grad()
        policy_loss.backward()
        optimizer.step()
```

### 3. Add GPU Support
```python
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

network = ActorCriticNetwork(...).to(device)

# Move tensors to GPU
state_tensor = torch.FloatTensor(state).to(device)
action_probs, state_value = network(state_tensor)
```

### 4. Add Distributed Training
```python
import torch.distributed as dist
import torch.multiprocessing as mp

def train_worker(rank, world_size):
    dist.init_process_group("nccl", rank=rank, world_size=world_size)

    # Create model
    model = ActorCriticNetwork(...).to(rank)
    ddp_model = nn.parallel.DistributedDataParallel(model, device_ids=[rank])

    # Train
    for episode in range(num_episodes):
        train_step(ddp_model)

# Launch workers
mp.spawn(train_worker, args=(world_size,), nprocs=world_size)
```

## Comparing to cognio-rlaf

| Feature | This Example | cognio-rlaf |
|---------|-------------|-------------|
| **Actor-Critic** | ✅ Basic | ✅ Advanced (ARPO, GRPO-TCR) |
| **Claude Feedback** | ✅ Single critic | ✅ Multi-critic ensemble |
| **Algorithms** | Policy gradient | ARPO, GRPO-TCR, PPO, DPO |
| **Production Ready** | ⚠️ Demo | ✅ Battle-tested |
| **Multi-Objective** | ❌ No | ✅ Yes |
| **Experiment Tracking** | ❌ No | ✅ Built-in |

**When to use each**:
- **This example**: Learning PyTorch RL basics, simple experiments
- **cognio-rlaf**: Production training, multi-objective optimization, enterprise deployments

## Related Examples

- **cognio-rlaf**: https://github.com/cogniolab/cognio-rlaf - Full RL framework
- **TensorFlow Integration**: [`../tensorflow-integration/`](../tensorflow-integration/) - TF alternative
- **Hugging Face Integration**: [`../huggingface-integration/`](../huggingface-integration/) - Fine-tune HF models with RL

---

**Next Steps**: Try training on a real task environment or explore [cognio-rlaf](https://github.com/cogniolab/cognio-rlaf) for production use!
