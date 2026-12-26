# Importar las bibliotecas necesarias
import numpy as np
import tensorflow as tf
import gym

# Configurar el entorno
env = gym.make("CartPole-v1")
state_shape = env.observation_space.shape[0]
num_actions = env.action_space.n

# Parámetros
learning_rate = 0.01
gamma = 0.99
num_episodes = 1000

# Crear la red de política
def build_policy_model():
    model = tf.keras.Sequential([
        tf.keras.layers.Dense(24, activation="relu", input_shape=(state_shape,)),
        tf.keras.layers.Dense(24, activation="relu"),
        tf.keras.layers.Dense(num_actions, activation="softmax"),
    ])
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
    )
    return model


policy_model = build_policy_model()

# Seleccionar una acción según la política
def choose_action(state):
    state = np.array(state, dtype=np.float32).reshape(1, state_shape)
    probabilities = policy_model.predict(state, verbose=0)[0]
    action = np.random.choice(num_actions, p=probabilities)
    return action

# Calcular recompensas descontadas
def discount_rewards(rewards):
    discounted = np.zeros_like(rewards, dtype=np.float32)
    cumulative = 0.0

    for i in reversed(range(len(rewards))):
        cumulative = cumulative * gamma + rewards[i]
        discounted[i] = cumulative

    if np.std(discounted) > 0:
        discounted = (discounted - np.mean(discounted)) / (np.std(discounted) + 1e-8)

    return discounted

# Entrenar con datos de un episodio
def train_on_episode(states, actions, rewards):
    discounted_rewards = discount_rewards(rewards)

    with tf.GradientTape() as tape:
        states = np.asarray(states, dtype=np.float32)
        action_probs = policy_model(states, training=True)

        action_indices = np.array(actions, dtype=np.int32)
        action_indices = tf.convert_to_tensor(action_indices)

        selected_action_probs = tf.gather_nd(
            action_probs,
            tf.stack([
                tf.range(tf.shape(action_probs)[0]),
                action_indices,
            ], axis=1),
        )

        loss = -tf.reduce_mean(
            tf.math.log(selected_action_probs + 1e-8)
            * tf.convert_to_tensor(discounted_rewards, dtype=tf.float32)
        )

    gradients = tape.gradient(loss, policy_model.trainable_variables)
    policy_model.optimizer.apply_gradients(
        zip(gradients, policy_model.trainable_variables)
    )

# Bucle principal de entrenamiento
for episode in range(num_episodes):
    reset_result = env.reset()
    state = reset_result[0] if isinstance(reset_result, tuple) else reset_result

    episode_states = []
    episode_actions = []
    episode_rewards = []

    done = False
    total_reward = 0

    while not done:
        action = choose_action(state)
        step_result = env.step(action)

        if len(step_result) == 5:
            next_state, reward, terminated, truncated, _ = step_result
            done = terminated or truncated
        else:
            next_state, reward, done, _ = step_result

        episode_states.append(np.array(state, dtype=np.float32))
        episode_actions.append(action)
        episode_rewards.append(reward)

        state = next_state
        total_reward += reward

    train_on_episode(
        np.array(episode_states),
        np.array(episode_actions),
        np.array(episode_rewards),
    )

    if (episode + 1) % 50 == 0:
        print(f"Episode: {episode + 1}, Total Reward: {total_reward}")

env.close()
