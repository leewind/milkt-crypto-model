"""Base statistics utilities for crypto model analysis."""

import numpy as np


def get_level(df, col, v):
    """Return the fraction of values in col that are <= v (i.e. 1 minus the fraction > v)."""
    return 1 - np.count_nonzero(df[col] > v) / len(df)
