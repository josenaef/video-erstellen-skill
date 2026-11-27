#!/usr/bin/env python3
"""Erzeugt ein ruhiges Musikbett (Fläche, Bass, leise Einzeltöne) rein rechnerisch.
Es wird kein fremdes Material verwendet, darum gibt es keine Rechtefragen.

  python3 musik.py <ausgabe.wav> <laenge_s> [sekunden_pro_akkord]

Die Länge sollte der Videolänge entsprechen (Ein- und Ausblendung sind eingerechnet).
Für einen anderen Charakter die Akkordfolge unten ändern (MIDI-Notennummern).
Für die Endfassung eines Kundenvideos ist lizenzierte Musik meist die bessere Wahl. Braucht numpy.
"""
import math, sys, wave
import numpy as np

if len(sys.argv) < 3:
    sys.exit(__doc__)
out = sys.argv[1]
T = float(sys.argv[2])
TAKT = float(sys.argv[3]) if len(sys.argv) > 3 else 6.25
sr = 48000
n = int(T * sr)
t = np.arange(n) / sr
rng = np.random.default_rng(7)

def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)

def env(t0, t1, att, rel):
    e = np.zeros(n)
    a = (t - t0) / att
    r = (t1 + rel - t) / rel
    e = np.clip(np.minimum(a, r), 0, 1)
    e[(t < t0) | (t > t1 + rel)] = 0
    return 0.5 - 0.5 * np.cos(np.pi * e)

# Akkordfolge D, h-Moll 7, G, A (Bass, Akkordtöne). Wird wiederholt, bis die Länge erreicht ist.
FOLGE = [(38, [57, 62, 64, 66]), (35, [57, 59, 62, 66]), (43, [55, 59, 62, 66]), (45, [57, 61, 64, 69])]
anzahl = max(2, round(T / TAKT))
cl = T / anzahl
chords = [FOLGE[i % len(FOLGE)] for i in range(anzahl)]
chords[-1] = (38, [57, 62, 66, 69])      # auf dem Grundakkord enden
L = np.zeros(n); R = np.zeros(n)
for i, (bass, notes) in enumerate(chords):
    t0, t1 = i * cl, (i + 1) * cl
    e = env(t0, t1 - 1.2, 1.8, 2.6)
    for j, m in enumerate(notes):
        f = hz(m)
        for det, pan in ((-0.0016, -0.5), (0.0016, 0.5)):
            ph = rng.uniform(0, 6.28)
            s = np.sin(2 * np.pi * f * (1 + det) * t + ph) + 0.30 * np.sin(4 * np.pi * f * (1 + det) * t) \
                + 0.10 * np.sin(6 * np.pi * f * (1 + det) * t)
            s *= e * 0.055 * (1 + 0.15 * np.sin(2 * np.pi * 0.11 * t + j))
            L += s * (0.5 - 0.5 * pan); R += s * (0.5 + 0.5 * pan)
    fb = hz(bass)
    b = (np.sin(2 * np.pi * fb * t) + 0.2 * np.sin(4 * np.pi * fb * t)) * env(t0, t1 - 0.8, 1.0, 1.8) * 0.16
    L += b; R += b
    # leise, glockige Einzeltöne
    step = cl / 8
    pat = [0, 2, 1, 3, 2, 3, 1, 2]
    for k, idx in enumerate(pat):
        if i == 0 and k < 4:
            continue
        ts = t0 + k * step
        f = hz(notes[idx] + 12)
        i0 = int(ts * sr)
        m_len = min(n - i0, int(2.2 * sr))
        if m_len <= 0:
            continue
        tt = np.arange(m_len) / sr
        p = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt / 0.45) * 0.085
        p *= np.minimum(1, tt / 0.004)
        pan = 0.35 if k % 2 else -0.35
        for d, g in ((0, 1.0), (int(0.375 * sr), 0.35), (int(0.75 * sr), 0.14)):
            if i0 + d + m_len <= n:
                L[i0 + d:i0 + d + m_len] += p * g * (0.5 - 0.5 * pan) * 2
                R[i0 + d:i0 + d + m_len] += p * g * (0.5 + 0.5 * pan) * 2
                pan = -pan

# Hall per FFT-Faltung
ir_n = int(2.6 * sr)
ti = np.arange(ir_n) / sr
def reverb(x, seed):
    r = np.random.default_rng(seed)
    ir = r.standard_normal(ir_n) * np.exp(-ti / 0.85)
    ir = np.convolve(ir, np.ones(24) / 24, mode="same")
    ir /= np.sqrt(np.sum(ir ** 2))
    N = 1 << int(np.ceil(np.log2(n + ir_n)))
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:n]
    return y
L = L + 0.30 * reverb(L, 1); R = R + 0.30 * reverb(R, 2)
fade = np.clip(t / 1.5, 0, 1) * np.clip((T - t) / 3.5, 0, 1)
L *= fade; R *= fade
peak = max(np.abs(L).max(), np.abs(R).max())
g = 0.5 / peak
st = np.stack([L * g, R * g], axis=1)
pcm = (np.clip(st, -1, 1) * 32767).astype("<i2")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print("musik ok", out, "peak", round(float(peak), 3))
