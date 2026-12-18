"""Time-varying pitch/energy envelopes for local narration only."""
import numpy as np

# Control points span each utterance. Ratios near 1 keep the voice recognizable.
CURVES = {
    "hook": ([1.05,1.01,.96,1.10,1.13,1.01,1.09],[1,.88,.91,1.18,1.1,1,1]),
    "rush": ([1.01,.98,1.05,1.03,.98],[1,.97,1.14,1,1]),
    "suspense": ([1.03,1,.96,1.06,.94,.92],[1,.95,.86,1.16,.98,.86]),
    "reveal": ([1,.95,1.08,1.18,1.12,1.01,.93,.92],[.8,.88,1,1.22,1.18,1.15,1,.96]),
}


def perform(samples,style):
    if style not in CURVES:
        return samples
    pitch,energy=CURVES[style]
    u=np.linspace(0,1,len(samples))
    step=np.interp(u,np.linspace(0,1,len(pitch)),pitch)
    gain=np.interp(u,np.linspace(0,1,len(energy)),energy)
    index=np.cumsum(step)
    data=np.interp(index*((len(samples)-1)/index[-1]),np.arange(len(samples)),samples)*gain
    return (data/max(1,np.abs(data).max()/.95)).astype("float32")
