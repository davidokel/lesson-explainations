"""Mouth shapes read from the speech itself, one per video frame.

Loudness opens the jaw; where the voice's energy sits in the spectrum shapes
the lips (low and dark: rounded "oo"/"oh"; bright: a wide "ee"; hiss: teeth
together). Shapes are held for at least two frames, as hand animators work
"on twos", so mouths read clearly instead of jittering, and lead the sound by
one frame, because a mouth that opens with or just before the sound looks in
sync while one that lags looks dubbed.

Codes: X rest (closed), M lips pressed (m, b, p and pauses inside a word),
S teeth (s, sh, f), E wide, A open, O round.
"""

import numpy as np

CODES = "XMSEAO"


def track(voice, rate, fps):
    """One code per frame for a mono voice track that starts at scene time 0."""
    hop = rate // fps
    frames = max(1, len(voice) // hop)
    voice = np.asarray(voice[: frames * hop], dtype=np.float32).reshape(frames, hop)
    rms = np.sqrt(np.mean(voice**2, axis=1)) + 1e-9
    peak = np.percentile(rms, 98) if rms.max() > 0 else 1.0
    level = np.clip((20 * np.log10(rms / peak) + 34) / 28, 0, 1)
    # Spectral centroid and zero crossings for each frame.
    window = np.hanning(hop)
    spectrum = np.abs(np.fft.rfft(voice * window, axis=1))
    freqs = np.fft.rfftfreq(hop, 1 / rate)
    centroid = (spectrum * freqs).sum(axis=1) / (spectrum.sum(axis=1) + 1e-9)
    crossings = np.mean(np.abs(np.diff(np.signbit(voice), axis=1)), axis=1)
    # Thresholds come from this clip's own spread, so a quiet or a loud voice
    # both get the full range of shapes rather than one stuck open.
    on = level >= 0.12
    if on.any():
        loud = np.percentile(rms[on], [20, 60])
        dark = np.percentile(centroid[on], 25)
    codes = []
    for r, lv, c, z in zip(rms, level, centroid, crossings):
        if lv < 0.12:
            codes.append("X")
        elif z > 0.25:
            codes.append("S")
        elif r < loud[0]:
            codes.append("M")
        elif c < dark:
            codes.append("O")
        elif r > loud[1]:
            codes.append("A")
        else:
            codes.append("E")
    # Hold each shape for two frames at least, and lead the sound by one.
    held = []
    for i, code in enumerate(codes):
        if held and len(held) >= 1 and i % 2 == 1:
            held.append(held[-1])
        else:
            held.append(code)
    return "".join(held[1:] + held[-1:])


def fallback(phrases, t):
    """A plausible mouth for silent previews: talking during each phrase."""
    for a, b, _ in phrases:
        if a <= t < b:
            return "AEOEMAES"[int((t - a) * 12) % 8]
    return "X"
