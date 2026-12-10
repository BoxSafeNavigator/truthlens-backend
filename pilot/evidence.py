"""Conservative evidence aggregation; not an authenticity detector."""
from math import isfinite


def summarize_frames(frames):
    """Aggregate validated timestamped model signals without inventing a verdict."""
    result = []
    previous = -1
    for frame in frames:
        t = frame['timestamp_ms']
        score = frame.get('signal')
        if type(t) is not int or t < 0 or t <= previous:
            raise ValueError('timestamps must be unique, increasing nonnegative integers')
        if score is not None and (type(score) not in (int, float) or not isfinite(score) or not 0 <= score <= 1):
            raise ValueError('invalid signal')
        previous = t
        result.append({'timestamp_ms': t, 'signal': score})
    observed = [f['signal'] for f in result if f['signal'] is not None]
    return {'verdict': 'INCONCLUSIVE', 'sample_count': len(result),
            'scored_count': len(observed), 'maximum_signal': max(observed, default=None),
            'frames': result, 'limitation': 'Signals are not calibrated authenticity probabilities.'}
