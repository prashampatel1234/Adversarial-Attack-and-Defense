"""Exact input gradients for scikit-learn ReLU networks."""


def forward(mlp, X):
    """Return the linear output of the last layer and the hidden ReLU masks."""
    masks, hidden = [], X
    last = len(mlp.coefs_) - 1
    for i, (weights, bias) in enumerate(zip(mlp.coefs_, mlp.intercepts_)):
        hidden = hidden @ weights + bias
        if i < last:
            masks.append(hidden > 0)
            hidden = hidden * masks[-1]
    return hidden, masks


def backward(mlp, masks, output_gradient):
    """Propagate a gradient at the linear output back to the input."""
    grad = output_gradient @ mlp.coefs_[-1].T
    for weights, mask in zip(mlp.coefs_[-2::-1], masks[::-1]):
        grad = (grad * mask) @ weights.T
    return grad
