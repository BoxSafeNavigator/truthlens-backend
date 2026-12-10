"""Bounded, deterministic sampling of decoded presentation timestamps."""
from bisect import bisect_left

MAX_FRAMES = 1_000_000
MAX_SAMPLES = 240


def select_timestamps(timestamps_ms, limit=24):
    """Select nearest actual timestamps to evenly spaced targets, including endpoints.

    Input is a sequence of decoded presentation timestamps in integer milliseconds.
    This is a sampling plan, not video decoding or authenticity inference.
    """
    if type(limit) is not int or not 2 <= limit <= MAX_SAMPLES:
        raise ValueError('limit must be an integer from 2 to 240')
    if len(timestamps_ms) > MAX_FRAMES:
        raise ValueError('too many timestamps')
    previous = -1
    for value in timestamps_ms:
        if type(value) is not int or value <= previous:
            raise ValueError('timestamps must be strictly increasing nonnegative integers')
        previous = value
    if len(timestamps_ms) <= limit:
        return list(timestamps_ms)
    start, end = timestamps_ms[0], timestamps_ms[-1]
    selected = {start, end}
    for i in range(1, limit - 1):
        target = start + (end - start) * i // (limit - 1)
        pos = bisect_left(timestamps_ms, target)
        choices = timestamps_ms[max(0, pos - 1):pos + 1]
        selected.add(min(choices, key=lambda t: (abs(t-target), t)))
    return sorted(selected)
