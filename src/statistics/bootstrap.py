import numpy as np
def confidence_interval(values, samples=1000, confidence=.95):
    values=np.asarray(values, dtype=float)
    if not len(values): return (0.0, 0.0)
    means=[np.mean(np.random.choice(values, len(values), replace=True)) for _ in range(samples)]
    low=(1-confidence)/2*100
    return tuple(round(float(x),3) for x in np.percentile(means,[low,100-low]))
