"""Small reusable confidence-interval helpers for repeated quantum experiments."""
import math

import numpy as np
from scipy.stats import t


def mean_t_confidence_interval(values, confidence=0.95):
    values = np.asarray(values, dtype=float)
    if values.ndim != 1 or values.size < 2:
        raise ValueError("At least two one-dimensional observations are required.")
    if not np.all(np.isfinite(values)):
        raise ValueError("Observations must be finite.")
    if not 0.0 < confidence < 1.0:
        raise ValueError("Confidence must be strictly between 0 and 1.")
    mean = float(np.mean(values))
    sd = float(np.std(values, ddof=1))
    critical = float(t.ppf((1.0 + confidence) / 2.0, values.size - 1))
    half_width = critical * sd / math.sqrt(values.size)
    return [mean - half_width, mean + half_width]
