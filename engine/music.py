"""Original, code-generated music beds and sound effects for Shade & Suite reels.

Everything here is synthesized from scratch with numpy (no samples, no loops
from anywhere else), so the audio is ours and copyright-free.
"""
import numpy as np

SR = 44100

# Warm, salon-friendly progressions (MIDI root-position 7th chords).
PROGRESSIONS = [
    [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]],  # Fmaj7 Em7 Dm7 Cmaj7
    [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]],  # Am7 Fmaj7 Cmaj7 G7
    [[50, 53, 57, 60], [55, 59, 62, 65], [48, 52, 55, 59], [57, 60, 64, 67]],  # Dm7 G7 Cmaj7 Am7
    [[51, 55, 58, 62], [53, 56, 60, 63], [55, 58, 62, 65], [48, 51, 55, 58]],  # Ebmaj7 Fm7 Gm7 Cm7
    [[52, 56, 59, 63], [49, 52, 56, 59], [45, 49, 52, 56], [47, 51, 54, 57]],  # Emaj7 C#m7 Amaj7 B7
]
PENTA = [0, 2, 4, 7, 9]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a, d, sustain=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (sustain + (1 - sustain) * np.exp(-t / max(d, 1e-4)))
    return e


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    # vectorised-ish one-pole using lfilter-free cumulative approach in chunks
    for i in range(0, len(x), 4096):
        seg = x[i:i + 4096]
        out = np.empty_like(seg)
        for j, v in enumerate(seg):
            acc = (1 - a) * v + a * acc
            out[j] = acc
        y[i:i + 4096] = out
    return y


def ep_note(m, dur, vel=1.0, rng=None):
    """Electric-piano-ish tone: a few decaying harmonics plus gentle tremolo."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    det = 1 + (rng.uniform(-1, 1) * 0.0015 if rng is not None else 0)
    s = (np.sin(2 * np.pi * f * det * t) * 1.0 * np.exp(-t / 1.8)
         + np.sin(2 * np.pi * 2 * f * t) * 0.35 * np.exp(-t / 0.35)
         + np.sin(2 * np.pi * 3 * f * t) * 0.12 * np.exp(-t / 0.15)
         + np.sin(2 * np.pi * 7 * f * t) * 0.03 * np.exp(-t / 0.04))
    trem = 1 + 0.08 * np.sin(2 * np.pi * 4.2 * t)
    a = np.minimum(1, t / 0.006)
    rel = np.ones(n)
    r = int(0.08 * SR)
    if n > r:
        rel[-r:] = np.linspace(1, 0, r)
    return s * trem * a * rel * vel


def kick(vel=1.0):
    n = int(0.32 * SR)
    t = np.arange(n) / SR
    f = 45 + 85 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.11) * vel


def clap(rng, vel=1.0):
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = noise - np.concatenate([[0], noise[:-1]]) * 0.6  # brighten
    e = np.exp(-t / 0.06) * (1 + 0.6 * (np.sin(2 * np.pi * 90 * t) > 0) * (t < 0.03))
    return noise * e * 0.35 * vel


def hat(rng, vel=1.0, open_=False):
    n = int((0.16 if open_ else 0.05) * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))
    x = np.diff(np.concatenate([[0], x]))
    return x * np.exp(-t / (0.05 if open_ else 0.012)) * 0.08 * vel


def bass_note(m, dur, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    e = np.minimum(1, t / 0.01) * np.exp(-t / 0.6)
    rel = np.ones(n)
    r = int(0.05 * SR)
    if n > r:
        rel[-r:] = np.linspace(1, 0, r)
    return s * e * rel * vel


def add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i]


def bed(duration, seed=0, bpm=None):
    rng = np.random.default_rng(seed)
    bpm = bpm or int(rng.choice([88, 92, 96, 100, 104]))
    beat = 60 / bpm
    prog = PROGRESSIONS[seed % len(PROGRESSIONS)]
    keyshift = int(rng.integers(-2, 3))
    n = int((duration + 1) * SR)
    keys = np.zeros(n)
    drums = np.zeros(n)
    bass = np.zeros(n)
    lead = np.zeros(n)
    bars = int(duration / (4 * beat)) + 2
    swing = 0.12 * beat
    for b in range(bars):
        t0 = b * 4 * beat
        chord = [m + keyshift for m in prog[b % 4]]
        # keys: chord on 1, re-voiced stab on the "and" of 2
        for k, m in enumerate(chord):
            add(keys, ep_note(m, 4 * beat, 0.22, rng), t0 + k * 0.012)
        for m in chord[1:]:
            add(keys, ep_note(m + 12, 0.6 * beat, 0.07, rng), t0 + 1.5 * beat + swing)
        # bass
        root = chord[0] - 12
        add(bass, bass_note(root, 1.4 * beat, 0.5), t0)
        add(bass, bass_note(root, 0.9 * beat, 0.38), t0 + 2.5 * beat + swing)
        add(bass, bass_note(root + 7, 0.5 * beat, 0.3), t0 + 3.5 * beat + swing)
        # drums
        add(drums, kick(0.9), t0)
        add(drums, kick(0.55), t0 + 2.5 * beat + swing * 0.5)
        add(drums, clap(rng, 0.8), t0 + beat)
        add(drums, clap(rng, 0.8), t0 + 3 * beat)
        for e in range(8):
            off = swing if e % 2 else 0
            add(drums, hat(rng, 0.9 if e % 2 == 0 else 0.55, open_=(e == 7 and b % 2)), t0 + e * beat / 2 + off)
        # sparse pentatonic lead, seeded
        if b % 2 == 1:
            base = prog[0][0] + keyshift + 24
            for s in range(int(rng.integers(2, 5))):
                when = t0 + rng.choice([0, 0.5, 1, 1.5, 2, 2.5, 3]) * beat
                m = base + int(rng.choice(PENTA)) + int(rng.choice([0, 12]))
                add(lead, ep_note(m, 0.7 * beat, 0.08, rng), when)
    keys = lowpass(keys, 2600)
    mix = keys * 0.9 + bass * 0.55 + drums * 0.75 + lead * 0.8
    return mix[: int(duration * SR)], bpm


def sfx_pop(rng):
    n = int(0.07 * SR)
    t = np.arange(n) / SR
    f = 700 + 900 * (t / t[-1])
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.025) * 0.22


def sfx_whoosh(rng):
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    x = lowpass(x, 1800) * 2
    e = np.sin(np.pi * t / t[-1]) ** 2
    return x * e * 0.12


def sfx_tick(rng):
    n = int(0.03 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2100 * t) * np.exp(-t / 0.006) * 0.2


def sfx_tap(rng):
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1300 * t) * np.exp(-t / 0.01) * 0.18


SFX = {"pop": sfx_pop, "whoosh": sfx_whoosh, "tick": sfx_tick, "tap": sfx_tap}


def score(duration, seed, events, path):
    """Write a stereo 16-bit wav: music bed + sound effects at event times."""
    import wave
    rng = np.random.default_rng(seed + 991)
    m, bpm = bed(duration, seed)
    fx = np.zeros_like(m)
    for kind, at in events:
        if kind in SFX and at < duration:
            add(fx, SFX[kind](rng), at)
    # gentle fade in / out so the loop back to the hook is clean
    fi, fo = int(0.03 * SR), int(0.45 * SR)
    m[:fi] *= np.linspace(0, 1, fi)
    m[-fo:] *= np.linspace(1, 0, fo)
    m = m / (np.max(np.abs(m)) + 1e-9) * 0.5
    mix = np.tanh((m + fx) * 1.3) * 0.84
    # tiny stereo width: delay the keys-heavy signal slightly on the right
    d = int(0.008 * SR)
    left = mix
    right = np.concatenate([mix[:d] * 0.9, mix[:-d]])
    st = np.stack([left, right], axis=1)
    data = (st * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return bpm
