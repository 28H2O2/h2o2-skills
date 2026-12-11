"""Pre-registered prune rule for instruction-text ablations.

Drop the larger text set unless its median beats the smaller set by at least
2 points. Do not change this margin after seeing replicate scores.
"""

MARGIN = 2


def median(values):
    if not values:
        raise ValueError("median of an empty score list")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def keep_larger(larger_scores, smaller_scores, margin=MARGIN):
    """Return True only when the larger text set clears the pre-registered margin."""
    return median(larger_scores) >= median(smaller_scores) + margin
