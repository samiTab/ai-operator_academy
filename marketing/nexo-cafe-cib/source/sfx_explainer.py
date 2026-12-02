"""Soft sound track for explainer.html (same synth sounds as sfx.py, fewer cues).

Usage: python3 sfx_explainer.py out.wav
"""
import sys
import numpy as np
import sfx

DUR = 40.0


def build():
    SR = sfx.SR
    track = np.zeros(int(DUR * SR) + SR)

    def at(t, s, g=1.0):
        o = int(t * SR)
        track[o:o + len(s)] += g * s[: len(track) - o]

    for t in (7.4, 14.6, 22.6, 29.0, 34.4):      # chapter changes
        at(t - 0.4, sfx.soft_whoosh(), 0.35)
    for t in (11.2, 17.6, 19.2):                 # mouse clicks in the app
        at(t, sfx.mouse_click(), 0.55)
    at(20.0, sfx.ding(), 0.45)                   # payment accepted
    at(32.3, sfx.impact(), 0.35)                 # "première fois" stamp
    at(36.6, sfx.chime(), 0.35)                  # end card

    track = track[: int(DUR * SR)]
    fo = int(0.8 * SR)
    track[-fo:] *= np.linspace(1, 0, fo)
    track = np.tanh(1.3 * track) / np.tanh(1.3)
    track *= 0.55 / max(1e-9, np.abs(track).max())
    return track


if __name__ == "__main__":
    sfx.write(sys.argv[1], build())
