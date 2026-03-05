"""
utils.py  —  Shared helpers: coin flip engine, stat functions.
"""

import numpy as np


def flip_coins(n: int, p_heads: float = 0.5, seed: int = None) -> np.ndarray:
    """
    Simulate n coin flips.
    Returns array of 1 (Heads) and 0 (Tails).
    p_heads: probability of Heads (0-1). Default 0.5 = fair coin.
    """
    rng = np.random.default_rng(seed)
    return rng.binomial(1, p_heads, size=n)


def running_proportion(flips: np.ndarray) -> np.ndarray:
    """Cumulative proportion of Heads after each flip."""
    return np.cumsum(flips) / np.arange(1, len(flips) + 1)


def longest_streak(flips: np.ndarray, value: int = 1) -> int:
    """Returns the length of the longest consecutive run of `value`."""
    best = cur = 0
    for f in flips:
        if f == value:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def streak_lengths(flips: np.ndarray, value: int = 1) -> list:
    """Returns list of all streak lengths for `value`."""
    streaks, cur = [], 0
    for f in flips:
        if f == value:
            cur += 1
        else:
            if cur > 0:
                streaks.append(cur)
            cur = 0
    if cur > 0:
        streaks.append(cur)
    return streaks


DARK_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(15,20,30,0.6)",
    font=dict(color="#e0e0e0"),
)
