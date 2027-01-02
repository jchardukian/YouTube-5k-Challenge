#!/usr/bin/env python3
"""Original ambient score, composed and synthesised in code (no samples, no third-party material).

  python3 production/engine/score.py OUT.wav SECONDS [--seed N]

Slow minor-key progression: soft string-like pad (detuned saws through a low-pass), a sparse
felt-piano motif (decaying harmonics), and a low pulse in the tense middle third. Mixed to sit
under narration at about -24 LUFS-ish (peak ~ -12 dBFS). Ours: free to use commercially.
"""
import argparse
import wave

import numpy as np

SR = 48000
# D minor - Bb - F - C  /  Gm - Dm - A - A  (bars of 4 s)
PROG = [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55], [43, 46, 50], [50, 53, 57], [45, 49, 52], [45, 49, 52]]
MOTIF = [74, 72, 69, 67, 69, 65, 64, 62]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lowpass(x, cutoff, order=4):
    """Vectorised FFT low-pass (no per-sample Python loop)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cutoff) ** (2 * order))
    return np.fft.irfft(X, len(x))


def pad(notes, dur, rng):
    t = np.arange(int(dur * SR)) / SR
    sig = np.zeros_like(t)
    for m in notes + [notes[0] - 12]:
        for det in (-0.12, 0.0, 0.11):
            f = hz(m) * 2 ** (det / 12)
            ph = rng.uniform(0, 2 * np.pi)
            sig += 2 * ((f * t + ph / (2 * np.pi)) % 1.0) - 1  # saw
    env = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.2)
    return sig * env / 12


def piano(m, dur):
    t = np.arange(int(dur * SR)) / SR
    f = hz(m)
    s = sum(np.sin(2 * np.pi * f * k * t) * (0.6 ** k) for k in range(1, 6))
    return s * np.exp(-t * 1.6) * np.minimum(1, t / 0.01) * 0.25


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("seconds", type=float)
    ap.add_argument("--seed", type=int, default=3)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    n = int(a.seconds * SR)
    mix = np.zeros(n + SR * 8)
    bar = 4.0
    i = 0
    t0 = 0.0
    while t0 < a.seconds:
        chord = PROG[i % len(PROG)]
        p = pad(chord, bar + 1.5, rng)
        s = int(t0 * SR)
        mix[s:s + len(p)] += p
        if i % 2 == 0:  # sparse motif, two notes per 8 s
            for k in range(2):
                m = MOTIF[(i + k) % len(MOTIF)]
                pn = piano(m, 3.5)
                st = int((t0 + k * 2.0) * SR)
                mix[st:st + len(pn)] += pn
        frac = t0 / max(a.seconds, 1)
        if 0.45 < frac < 0.75:  # low pulse for the tense middle section
            for b in range(4):
                tt = np.arange(int(0.5 * SR)) / SR
                k = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 9) * 0.35
                st = int((t0 + b) * SR)
                mix[st:st + len(k)] += k
        t0 += bar
        i += 1
    mix = lowpass(mix[:n], 1800.0)
    fade = int(3 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 10 ** (-12 / 20)
    st = np.stack([mix, np.roll(mix, int(0.011 * SR))], 1)  # slight stereo width
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print(a.out, a.seconds)


if __name__ == "__main__":
    main()
