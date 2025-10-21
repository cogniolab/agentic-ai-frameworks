#!/usr/bin/env python3
"""
TensorFlow Agent Training Example
Demonstrates DQN agent training using TensorFlow and TF-Agents
"""

import os
import tensorflow as tf
from tf_agents.agents.dqn import dqn_agent
from tf_agents.drivers import dynamic_step_driver
from tf_agents.environments import suite_gym, tf_py_environment
from tf_agents.eval import metric_utils
from tf_agents.metrics import tf_metrics
from tf_agents.networks import q_network
from tf_agents.policies import random_tf_policy
from tf_agents.replay_buffers import tf_uniform_replay_buffer
from tf_agents.trajectories import trajectory
from tf_agents.utils import common
import numpy as np


class TensorFlowAgentTrainer:
    """Train agent using TensorFlow and TF-Agents framework"""

    def __init__(self, env_name='CartPole-v0'):
        # Environment setup
        print(f"🧮 Initializing TensorFlow Agent Trainer")
        print(f"Environment: {env_name}")
        print(f"TensorFlow version: {tf.__version__}\n")

        # Create training and evaluation environments
        self.train_py_env = suite_gym.load(env_name)
        self.eval_py_env = suite_gym.load(env_name)

        self.train_env = tf_py_environment.TFPyEnvironment(self.train_py_env)
        self.eval_env = tf_py_environment.TFPyEnvironment(self.eval_py_env)

        # Hyperparameters
        self.num_iterations = 10000
        self.initial_collect_steps = 1000
        self.collect_steps_per_iteration = 1
        self.replay_buffer_max_length = 100000

        self.batch_size = 64
        self.learning_rate = 1e-3
        self.log_interval = 500
        self.eval_interval = 1000

        # Create Q-Network
        self.q_net = self._create_q_network()

        # Create DQN Agent
        self.agent = self._create_agent()

        # Create replay buffer
        self.replay_buffer = self._create_replay_buffer()

        # Policies
        self.random_policy = random_tf_policy.RandomTFPolicy(
            self.train_env.time_step_spec(),
            self.train_env.action_spec()
        )

        # Metrics
        self.train_metrics = [
            tf_metrics.NumberOfEpisodes(),
            tf_metrics.EnvironmentSteps(),
            tf_metrics.AverageReturnMetric(),
            tf_metrics.AverageEpisodeLengthMetric(),
        ]

    def _create_q_network(self):
        """Create Q-Network for DQN agent"""
        fc_layer_params = (100, 50)  # Hidden layers

        return q_network.QNetwork(
            self.train_env.observation_spec(),
            self.train_env.action_spec(),
            fc_layer_params=fc_layer_params
        )

    def _create_agent(self):
        """Create DQN agent"""
        optimizer = tf.keras.optimizers.Adam(learning_rate=self.learning_rate)

        train_step_counter = tf.Variable(0)

        agent = dqn_agent.DqnAgent(
            self.train_env.time_step_spec(),
            self.train_env.action_spec(),
            q_network=self.q_net,
            optimizer=optimizer,
            td_errors_loss_fn=common.element_wise_squared_loss,
            train_step_counter=train_step_counter
        )

        agent.initialize()
        return agent

    def _create_replay_buffer(self):
        """Create replay buffer for experience storage"""
        return tf_uniform_replay_buffer.TFUniformReplayBuffer(
            data_spec=self.agent.collect_data_spec,
            batch_size=self.train_env.batch_size,
            max_length=self.replay_buffer_max_length
        )

    def collect_data(self, num_steps, policy=None):
        """Collect experience data"""
        if policy is None:
            policy = self.random_policy

        driver = dynamic_step_driver.DynamicStepDriver(
            self.train_env,
            policy,
            observers=[self.replay_buffer.add_batch] + self.train_metrics,
            num_steps=num_steps
        )

        driver.run()

    def compute_avg_return(self, num_episodes=5):
        """Evaluate policy performance"""
        total_return = 0.0
        for _ in range(num_episodes):
            time_step = self.eval_env.reset()
            episode_return = 0.0

            while not time_step.is_last():
                action_step = self.agent.policy.action(time_step)
                time_step = self.eval_env.step(action_step.action)
                episode_return += time_step.reward

            total_return += episode_return

        avg_return = total_return / num_episodes
        return avg_return.numpy()[0]

    def train(self):
        """Main training loop"""
        print("=" * 70)
        print("🚀 Starting Training")
        print("=" * 70)

        # Initial data collection with random policy
        print(f"\n📊 Collecting {self.initial_collect_steps} initial steps...")
        self.collect_data(self.initial_collect_steps, self.random_policy)
        print("✅ Initial collection complete\n")

        # Dataset for training
        dataset = self.replay_buffer.as_dataset(
            num_parallel_calls=3,
            sample_batch_size=self.batch_size,
            num_steps=2
        ).prefetch(3)

        iterator = iter(dataset)

        # Training loop
        self.agent.train = common.function(self.agent.train)

        self.agent.train_step_counter.assign(0)

        avg_return = self.compute_avg_return()
        returns = [avg_return]

        print(f"{'Iteration':<10} | {'Avg Return':<12} | {'Episodes':<10} | {'Steps':<10}")
        print("-" * 70)
        print(f"{0:<10} | {avg_return:<12.2f} | {0:<10} | {0:<10}")

        for iteration in range(1, self.num_iterations + 1):
            # Collect a few steps using collect_policy and save to replay buffer
            self.collect_data(self.collect_steps_per_iteration, self.agent.collect_policy)

            # Sample a batch of data from the buffer and update the agent's network
            experience, _ = next(iterator)
            train_loss = self.agent.train(experience).loss

            step = self.agent.train_step_counter.numpy()

            # Log progress
            if iteration % self.log_interval == 0:
                num_episodes = self.train_metrics[0].result().numpy()
                num_steps = self.train_metrics[1].result().numpy()
                print(f"{iteration:<10} | {'---':<12} | {num_episodes:<10} | {num_steps:<10}")

            # Evaluate
            if iteration % self.eval_interval == 0:
                avg_return = self.compute_avg_return()
                returns.append(avg_return)
                num_episodes = self.train_metrics[0].result().numpy()
                num_steps = self.train_metrics[1].result().numpy()
                print(f"{iteration:<10} | {avg_return:<12.2f} | {num_episodes:<10} | {num_steps:<10}")

        print("\n" + "=" * 70)
        print("✅ Training Complete!")
        print("=" * 70)

        # Final evaluation
        final_avg_return = self.compute_avg_return(num_episodes=10)
        print(f"\n📊 Final Average Return (10 episodes): {final_avg_return:.2f}")

        return returns


def run_example():
    """Run training example"""
    print("=" * 80)
    print("🧮 TensorFlow Agent Training Demo")
    print("=" * 80)
    print()

    # Check TensorFlow
    print(f"TensorFlow version: {tf.__version__}")
    print(f"GPUs available: {len(tf.config.list_physical_devices('GPU'))}")
    print()

    # Create trainer
    trainer = TensorFlowAgentTrainer(env_name='CartPole-v0')

    # Train
    returns = trainer.train()

    print(f"\n📈 Training Summary:")
    print(f"  Initial return: {returns[0]:.2f}")
    print(f"  Final return: {returns[-1]:.2f}")
    print(f"  Improvement: {returns[-1] - returns[0]:.2f} ({((returns[-1] - returns[0]) / returns[0] * 100):.1f}%)")


if __name__ == "__main__":
    # Suppress TF warnings for cleaner output
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

    run_example()
