{"id":"48324","variant":"standard"}
# fl/secure_aggregator.py
import numpy as np
from typing import List, Dict
import secrets

class SecureAggregator:
    def __init__(self, dp_epsilon: float = None, dp_delta: float = None, dp_clip: float = 1.0):
        """
        dp_epsilon: If provided, add DP Gaussian noise with sigma computed from epsilon (approx)
        dp_clip: clip L2 norm of updates
        """
        self.dp_epsilon = dp_epsilon
        self.dp_delta = dp_delta
        self.dp_clip = dp_clip

    def clip_and_serialize(self, model_update: List[float]) -> np.ndarray:
        arr = np.array(model_update, dtype=float)
        norm = np.linalg.norm(arr)
        if norm > self.dp_clip:
            arr = arr * (self.dp_clip / norm)
        return arr

    def aggregate(self, local_model_updates: List[List[float]]) -> Dict:
        """
        Simple (non-MPC) secure aggregator: average of clipped updates + optional DP noise.
        Replace with MPyC or CrypTen for cryptographic privacy.
        """
        if not local_model_updates:
            return {"weights": [], "count": 0}
        arrs = [self.clip_and_serialize(u) for u in local_model_updates]
        stacked = np.stack(arrs)
        avg = np.mean(stacked, axis=0)
        if self.dp_epsilon:
            sigma = self._approx_sigma(self.dp_epsilon, self.dp_delta, len(local_model_updates))
            noise = np.random.normal(0, sigma, size=avg.shape)
            avg = avg + noise
        return {"weights": avg.tolist(), "count": len(local_model_updates)}

    def _approx_sigma(self, epsilon, delta, n):
        # Placeholder: Real sigma depends on mechanism and composition; use privacy accountant libraries
        # Very rough heuristic:
        if epsilon <= 0:
            return 0.0
        return max(1.0, (1.0/epsilon) * np.sqrt(2 * np.log(1.25/delta))) if delta else 1.0

