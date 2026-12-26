"""MalGAN-style attack adapted to continuous PE features.

A generator network reads a malware sample plus noise and outputs a perturbation.
It is trained so that the surrogate, acting as the substitute detector, scores the
perturbed malware as benign.

Differences from MalGAN (Hu and Tan, 2017):
- the original uses binary API-call features and can only add features; here the
  features are continuous and may go up or down, limited by epsilon;
- the original trains the substitute on labels queried from the black-box detector,
  alternating with the generator; here the surrogate is trained once on labelled
  validation data and then fixed, and no detector is queried;
- outputs are projected onto the raw-space PE constraints.
"""
import numpy as np
import torch
from torch import nn

import config

torch.set_num_threads(1)           # small network; also keeps runs repeatable


class MalGANAttack:
    def __init__(self, surrogate, constraints, epsilon=config.EPSILON, noise_dim=10,
                 hidden_dim=64, epochs=30, batch_size=256, lr=1e-3,
                 random_state=config.SEED):
        self.surrogate = surrogate
        self.constraints = constraints
        self.epsilon = epsilon
        self.noise_dim = noise_dim
        self.hidden_dim = hidden_dim
        self.epochs = epochs
        self.batch_size = batch_size
        self.lr = lr
        self.random_state = random_state
        self.generator = None

    def fit(self, X_malware):
        """Train the generator. Pass validation malware only, never test samples."""
        n_features = X_malware.shape[1]
        rng = np.random.default_rng(self.random_state)
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(self.random_state)
            self.generator = nn.Sequential(
                nn.Linear(n_features + self.noise_dim, self.hidden_dim), nn.ReLU(),
                nn.Linear(self.hidden_dim, self.hidden_dim), nn.ReLU(),
                nn.Linear(self.hidden_dim, n_features), nn.Tanh()).double()
        optimiser = torch.optim.Adam(self.generator.parameters(), lr=self.lr)

        for _ in range(self.epochs):
            order = rng.permutation(len(X_malware))
            for start in range(0, len(order), self.batch_size):
                X = X_malware[order[start:start + self.batch_size]]
                delta = self._delta(X, rng)
                X_adv = self.constraints.project(X + delta.detach().numpy(), X, self.epsilon)
                # Loss is -log(1 - D(x_adv)), D being the malware probability. Its
                # gradient is taken at the projected sample and passed straight
                # through the projection to the generator output.
                p = self.surrogate.predict_proba(X_adv)
                grad = p[:, None] * self.surrogate.score_gradient(X_adv) / len(X)
                optimiser.zero_grad()
                delta.backward(torch.from_numpy(grad))
                optimiser.step()
        return self

    def perturb(self, X):
        if self.generator is None:
            raise ValueError("Generator not trained. Run fit() first.")
        with torch.no_grad():
            delta = self._delta(X, np.random.default_rng(self.random_state)).numpy()
        return self.constraints.project(X + delta, X, self.epsilon)

    def _delta(self, X, rng):
        # arcsinh compresses the very large values of ImageBase and CheckSum.
        noise = rng.uniform(0, 1, (len(X), self.noise_dim))
        inputs = torch.from_numpy(np.hstack((np.arcsinh(X), noise)))
        return self.epsilon * self.generator(inputs)
