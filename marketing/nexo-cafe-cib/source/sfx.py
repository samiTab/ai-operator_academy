"""Synthesize the sound-effect track for the Nexo café CIB video.

Usage: python3 sfx.py fr|ar out.wav
Every sound is generated from scratch (no samples, no licensing).
Cue times mirror the animation timeline in video.html / video_ar.html.
"""
import sys, wave
import numpy as np

SR = 48000
DUR = 45.0
rng = np.random.default_rng(7)


def env(n, a=0.005, d=0.1):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
    return e


def svf_sweep(x, f0, f1, q=0.7, curve=None):
    """State-variable band-pass whose centre moves f0 -> f1 (log sweep)."""
    n = len(x)
    k = np.linspace(0, 1, n) if curve is None else curve
    fc = f0 * (f1 / f0) ** k
    f = 2 * np.sin(np.pi * np.minimum(fc, SR / 6) / SR)
    low = band = 0.0
    out = np.empty(n)
    for i in range(n):
        high = x[i] - low - q * band
        band += f[i] * high
        low += f[i] * band
        out[i] = band
    return out


def whoosh(dur=0.55, f0=300, f1=4000, peak=0.6):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    shape = np.sin(np.pi * t ** 0.8) ** 2  # rise then fall
    sweep = np.where(t < peak, t / peak, 1 - (t - peak) / (1 - peak) * 0.6)
    y = svf_sweep(rng.standard_normal(n), f0, f1, q=0.9, curve=sweep)
    return y * shape


def tone(freq0, freq1, dur, decay, harm=(1.0,), a=0.002):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq0 * (freq1 / freq0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(h * np.sin((i + 1) * ph) for i, h in enumerate(harm))
    return y * env(n, a, decay)


def click():
    n = int(0.06 * SR)
    burst = rng.standard_normal(n) * env(n, 0.0005, 0.004)
    body = tone(2400, 1500, 0.06, 0.012)
    return 0.6 * burst + 0.8 * body


def pop(f0=900, f1=320):
    y = tone(f0, f1, 0.14, 0.05, harm=(1, 0.25))
    c = click()
    y[: len(c)] += 0.15 * c
    return y


def tick():
    return 0.5 * tone(1700, 1500, 0.05, 0.015)


def impact():
    low = tone(140, 45, 0.45, 0.16, harm=(1, 0.3))
    n = int(0.25 * SR)
    nz = svf_sweep(rng.standard_normal(n), 900, 200, q=1.2) * env(n, 0.001, 0.05)
    out = np.zeros(int(0.45 * SR))
    out += low
    out[:n] += 1.4 * nz
    return out


def ding():
    a = tone(1318.5, 1318.5, 0.9, 0.35, harm=(1, 0.35, 0.12))
    b = tone(1760.0, 1760.0, 0.9, 0.4, harm=(1, 0.3, 0.1))
    out = np.zeros(int(1.05 * SR))
    out[: len(a)] += a
    out[int(0.11 * SR): int(0.11 * SR) + len(b)] += b
    return out * 0.55


def boing():
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 260 + 260 * (t / 0.45) + 25 * np.sin(2 * np.pi * 18 * t)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.004, 0.16)
    return y


def chime():
    notes = [523.25, 659.25, 783.99, 1046.5]
    out = np.zeros(int(1.6 * SR))
    for i, fr in enumerate(notes):
        s = tone(fr, fr, 1.2, 0.45, harm=(1, 0.4, 0.15)) * 0.5
        o = int(i * 0.09 * SR)
        out[o:o + len(s)] += s
    return out


def scribble():
    n = int(0.45 * SR)
    t = np.linspace(0, 1, n)
    y = svf_sweep(rng.standard_normal(n), 2500, 5000, q=2.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * t * 0.45))
    return y * np.sin(np.pi * t) ** 0.5 * 0.5


def mouse_click():
    """Soft mouse click: muffled press + lighter release ~70 ms later."""
    def part(f, g):
        n = int(0.03 * SR)
        nz = svf_sweep(rng.standard_normal(n), f, f * 0.8, q=0.5) * env(n, 0.0003, 0.0035)
        body = tone(f * 0.45, f * 0.4, 0.03, 0.006) * 0.4
        return g * (nz + body)
    out = np.zeros(int(0.12 * SR))
    a = part(2200, 1.0); b = part(2600, 0.55)
    out[: len(a)] += a
    o = int(0.07 * SR); out[o:o + len(b)] += b
    return out


def soft_whoosh(dur=0.75):
    """Airy, low-key transition: wide band, low sweep, slow attack."""
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    shape = np.sin(np.pi * t) ** 2.2
    sweep = np.sin(np.pi * t) ** 0.7
    y = svf_sweep(rng.standard_normal(n), 160, 1300, q=1.5, curve=sweep)
    return y * shape


def build(version):
    track = np.zeros(int(DUR * SR) + SR)

    def at(t, s, g=1.0):
        o = int(t * SR)
        track[o:o + len(s)] += g * s[: len(track) - o]

    # soft transitions, centred on each scene cut
    for t in (4.2, 8.6, 13.4, 20.4, 27.2, 33.8, 40.3):
        at(t - 0.4, soft_whoosh(), 0.35)

    at(2.05, impact(), 0.35)           # "50 DA" lands
    at(15.6, mouse_click(), 0.55)      # click CIB / Edahabia
    at(18.3, mouse_click(), 0.55)      # click "Commander"
    at(23.0, ding(), 0.45)             # paid online
    at(25.05, impact(), 0.4)           # "0 DA en especes" stamp
    at(37.85, impact(), 0.35)          # "Sans cash" stamp
    at(42.8, chime(), 0.35)            # end card

    track = track[: int(DUR * SR)]
    fo = int(0.8 * SR)
    track[-fo:] *= np.linspace(1, 0, fo)
    track = np.tanh(1.3 * track) / np.tanh(1.3)
    track *= 0.55 / max(1e-9, np.abs(track).max())
    return track


def write(path, y):
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(stereo.tobytes())


if __name__ == "__main__":
    write(sys.argv[2], build(sys.argv[1]))
