# TensorFlow + TF-Agents Integration

This example demonstrates **DQN agent training** using TensorFlow and the TF-Agents framework.

## What It Shows

✅ **TensorFlow**: Deep learning framework for AI agents
✅ **TF-Agents**: Google's RL library for TensorFlow
✅ **DQN Algorithm**: Deep Q-Network for value-based RL
✅ **Experience Replay**: Efficient training with replay buffer

## Use Case

Train agents using TensorFlow for:
- Clients preferring TensorFlow ecosystem
- Production deployment with TensorFlow Serving
- Integration with Google Cloud (Vertex AI)
- Mobile deployment with TensorFlow Lite

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python tf_agent_training.py
```

## Example Output

```
🧮 TensorFlow Agent Training Demo
================================================================================

TensorFlow version: 2.13.0
GPUs available: 1

🚀 Starting Training
======================================================================

📊 Collecting 1000 initial steps...
✅ Initial collection complete

Iteration  | Avg Return   | Episodes   | Steps
----------------------------------------------------------------------
0          | 22.40        | 0          | 0
500        | ---          | 45         | 2145
1000       | 48.60        | 89         | 4289
...
10000      | 195.20       | 512        | 25678

======================================================================
✅ Training Complete!
======================================================================

📊 Final Average Return (10 episodes): 198.30

📈 Training Summary:
  Initial return: 22.40
  Final return: 198.30
  Improvement: 175.90 (785.3%)
```

## Architecture

### Q-Network

```python
# Neural network approximating Q-function: Q(state, action) → value
q_network = QNetwork(
    observation_spec,
    action_spec,
    fc_layer_params=(100, 50)  # Two hidden layers: 100 → 50 neurons
)
```

### DQN Agent

```python
agent = DqnAgent(
    time_step_spec,
    action_spec,
    q_network=q_network,
    optimizer=tf.keras.optimizers.Adam(lr=1e-3),
    td_errors_loss_fn=element_wise_squared_loss
)
```

### Training Loop

```python
# 1. Collect experience
for step in range(num_steps):
    action = agent.policy.action(time_step)
    next_time_step = env.step(action)
    replay_buffer.add(time_step, action, next_time_step)

# 2. Sample batch from replay buffer
experience_batch = replay_buffer.sample(batch_size=64)

# 3. Update Q-network
loss = agent.train(experience_batch)
```

## Why TensorFlow for RL?

### Advantages
- ✅ **TensorFlow Serving** - Easy production deployment
- ✅ **TF-Agents** - Google's official RL library
- ✅ **TFLite** - Mobile/edge deployment
- ✅ **Vertex AI** - Seamless GCP integration
- ✅ **Distributed training** - Built-in multi-GPU support

### When to Use TensorFlow vs PyTorch
| Use Case | TensorFlow | PyTorch |
|----------|-----------|---------|
| **Production deployment** | ✅ Better (TF Serving) | ⚠️ Requires extra work |
| **Research/prototyping** | ⚠️ More verbose | ✅ Faster iteration |
| **Mobile deployment** | ✅ TFLite support | ⚠️ Limited |
| **Cloud integration** | ✅ Vertex AI, SageMaker | ✅ SageMaker |
| **Custom algorithms** | ⚠️ Harder | ✅ Easier |

**Recommendation**:
- Use **TensorFlow** when deploying to production, especially with TF Serving or mobile
- Use **PyTorch** for research and custom algorithm development
- Use **both** if you need maximum flexibility (train in PyTorch, deploy in TensorFlow)

## TF-Agents Algorithms

This example uses DQN, but TF-Agents supports many RL algorithms:

| Algorithm | Type | Best For |
|-----------|------|----------|
| **DQN** | Value-based | Discrete actions (this example) |
| **DDPG** | Actor-critic | Continuous actions |
| **TD3** | Actor-critic | Continuous + stability |
| **SAC** | Actor-critic | Continuous + sample efficiency |
| **PPO** | Policy gradient | General purpose |
| **REINFORCE** | Policy gradient | Simple problems |

### Switching Algorithms

```python
# DQN (this example)
from tf_agents.agents.dqn import dqn_agent
agent = dqn_agent.DqnAgent(...)

# PPO
from tf_agents.agents.ppo import ppo_agent
agent = ppo_agent.PPOAgent(...)

# SAC
from tf_agents.agents.sac import sac_agent
agent = sac_agent.SacAgent(...)
```

## Production Enhancements

### 1. Add TensorBoard Logging

```python
from tf_agents.utils import common
import datetime

# Create summary writer
current_time = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
train_log_dir = f'logs/gradient_tape/{current_time}/train'
train_summary_writer = tf.summary.create_file_writer(train_log_dir)

# Log metrics
with train_summary_writer.as_default():
    tf.summary.scalar('loss', train_loss, step=step)
    tf.summary.scalar('avg_return', avg_return, step=step)

# View in TensorBoard
# tensorboard --logdir logs/gradient_tape
```

### 2. Save and Load Models

```python
# Save policy
checkpoint_dir = './checkpoints'
train_checkpointer = common.Checkpointer(
    ckpt_dir=checkpoint_dir,
    max_to_keep=5,
    agent=agent,
    policy=agent.policy,
    replay_buffer=replay_buffer
)

# Save checkpoint
train_checkpointer.save(global_step)

# Load checkpoint
train_checkpointer.initialize_or_restore()
```

### 3. Deploy with TensorFlow Serving

```python
# Export policy for serving
from tf_agents.policies import policy_saver

saver = policy_saver.PolicySaver(agent.policy)
saver.save('exported_policy')

# Serve with TensorFlow Serving
# docker run -p 8501:8501 \
#   --mount type=bind,source=/path/to/exported_policy,target=/models/policy \
#   -e MODEL_NAME=policy \
#   -t tensorflow/serving
```

### 4. Add Distributed Training

```python
# Multi-GPU strategy
strategy = tf.distribute.MirroredStrategy()

with strategy.scope():
    # Create agent inside strategy scope
    agent = dqn_agent.DqnAgent(...)

# Training automatically distributed across GPUs
```

### 5. Add Prioritized Experience Replay

```python
from tf_agents.replay_buffers import tf_uniform_replay_buffer
from tf_agents.replay_buffers import prioritized_replay_buffer

# Replace uniform replay with prioritized
replay_buffer = prioritized_replay_buffer.TFPrioritizedReplayBuffer(
    data_spec=agent.collect_data_spec,
    batch_size=train_env.batch_size,
    max_length=replay_buffer_max_length
)
```

## Comparing to PyTorch

| Feature | TensorFlow (This Example) | PyTorch |
|---------|--------------------------|---------|
| **Framework** | TF-Agents | Custom / Stable-Baselines3 |
| **Training Speed** | ⚠️ Slower graph building | ✅ Faster eager execution |
| **Deployment** | ✅ TF Serving, TFLite | ⚠️ TorchServe, ONNX |
| **Debugging** | ⚠️ Harder (graph mode) | ✅ Easier (eager mode) |
| **Mobile** | ✅ TFLite | ⚠️ PyTorch Mobile |
| **Cloud** | ✅ Vertex AI, SageMaker | ✅ SageMaker |

**Best Practice**:
- Train models in **PyTorch** for faster iteration
- Convert to **TensorFlow** for production deployment
- Use **ONNX** for cross-framework compatibility

## Integration with Claude

```python
from anthropic import Anthropic

def evaluate_with_claude(state, action, outcome):
    """Use Claude to evaluate agent action quality"""
    claude = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    prompt = f"""
    Evaluate this agent action:
    State: {state}
    Action: {action}
    Outcome: {outcome}

    Rate from 0.0 (poor) to 1.0 (excellent).
    """

    response = claude.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=50,
        messages=[{"role": "user", "content": prompt}]
    )

    return float(response.content[0].text.strip())

# Use in reward shaping
def shaped_reward(env_reward, state, action, outcome):
    claude_score = evaluate_with_claude(state, action, outcome)
    return 0.7 * env_reward + 0.3 * claude_score
```

## Related Examples

- **PyTorch Integration**: [`../pytorch-integration/`](../pytorch-integration/) - Actor-critic with PyTorch
- **cognio-rlaf**: https://github.com/cogniolab/cognio-rlaf - Production RL framework with multi-perspective feedback
- **LangChain Integration**: [`../langchain-integration/`](../langchain-integration/) - Agent orchestration

---

**Next Steps**: Try training on a custom environment or explore TF-Agents' advanced algorithms!
