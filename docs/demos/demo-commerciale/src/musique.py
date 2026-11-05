"""Musique d'accompagnement générée par programme (aucun échantillon externe, donc aucun droit à gérer).

Nappe d'accords lente, arpège discret à partir de la révélation du produit, pulsation légère pendant la démonstration,
puis accord final tenu sur la signature. Réverbération simple par lignes à retard.
"""
import numpy as np
from scipy.signal import lfilter

BPM = 92
BEAT = 60 / BPM
# Progression (fréquences MIDI) : Dmaj9 – Bm9 – Gmaj9 – A6sus4, deux mesures chacun
CHORDS = [[50, 57, 61, 64, 66, 69], [47, 54, 57, 61, 62, 66], [43, 50, 54, 57, 59, 62], [45, 52, 54, 57, 59, 62]]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def tone(f, dur, sr, harmonics=(1, .35, .18, .08), detune=0.0):
    t = np.arange(int(dur * sr)) / sr
    out = np.zeros_like(t)
    for k, a in enumerate(harmonics, 1):
        out += a * np.sin(2 * np.pi * f * k * (1 + detune) * t + k)
    return out


def envelope(n, sr, attack, release):
    e = np.ones(n)
    a, r = min(n, int(attack * sr)), min(n, int(release * sr))
    e[:a] = np.linspace(0, 1, a) ** 2
    if r:
        e[-r:] *= np.linspace(1, 0, r) ** 2
    return e


def reverb(x, sr):
    out = x.copy()
    for d, g in ((0.0297, .7), (0.0371, .68), (0.0411, .66), (0.0437, .64)):
        k = int(d * sr)
        b, a = [1], np.zeros(k + 1); a[0] = 1; a[k] = -g
        out += 0.25 * lfilter(b, a, x)
    return out


def compose(duration, sr, scene_starts):
    starts = dict((sid, t) for t, sid in scene_starts)
    n = int(duration * sr)
    L, R = np.zeros(n), np.zeros(n)
    bar = 4 * BEAT
    seg = 2 * bar
    arp_from, pulse_from, pulse_to = starts['revelation'] + 2.0, starts['dashboard'], starts['valeur'] + 4
    final = starts['signature'] + 1.0

    def add(sig, at, pan=0.0):
        i = int(at * sr)
        if i >= n:
            return
        sig = sig[:n - i]
        L[i:i + len(sig)] += sig * (1 - pan) / 2 * 2 ** .5
        R[i:i + len(sig)] += sig * (1 + pan) / 2 * 2 ** .5

    # Nappe : un accord toutes les deux mesures, jusqu'à l'accord final
    t, c = 0.0, 0
    while t < final:
        chord = CHORDS[c % len(CHORDS)]
        dur = min(seg + 1.5, final - t + 1.5)
        for j, m in enumerate(chord):
            s = tone(hz(m), dur, sr, (1, .3, .12), detune=0.0015 * (j % 3 - 1))
            add(0.045 * s * envelope(len(s), sr, 1.6, 1.8), t, pan=(j / (len(chord) - 1) - .5) * .8)
        t += seg; c += 1
    # Accord final tenu (Dmaj9 ouvert)
    fdur = duration - final + 0.1
    for j, m in enumerate([38, 50, 57, 61, 64, 69, 73]):
        s = tone(hz(m), fdur, sr, (1, .25, .1))
        add(0.05 * s * envelope(len(s), sr, 0.8, 3.0), final, pan=(j / 6 - .5) * .9)

    # Arpège : croches sur les notes de l'accord en cours, une octave au-dessus
    t, i = arp_from, 0
    pattern = [0, 2, 3, 5, 4, 2, 3, 1]
    while t < final - BEAT:
        chord = CHORDS[int(t // seg) % len(CHORDS)]
        m = chord[pattern[i % 8] % len(chord)] + 12
        s = tone(hz(m), 0.9, sr, (1, .2, .05))
        decay = np.exp(-np.arange(len(s)) / sr * 5.5)
        ramp = min(1.0, (t - arp_from) / 6)  # entrée progressive
        add(0.035 * ramp * s * decay * envelope(len(s), sr, 0.004, 0.05), t, pan=0.35 if i % 2 else -0.35)
        t += BEAT / 2; i += 1

    # Pulsation grave très douce sur les temps 1 et 3
    t = pulse_from
    while t < pulse_to:
        k = int(0.35 * sr)
        tt = np.arange(k) / sr
        f = 55 * (1 + 1.2 * np.exp(-tt * 30))
        s = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 9)
        fade = min(1.0, (t - pulse_from) / 4, (pulse_to - t) / 3)
        add(0.10 * max(fade, 0) * s, t)
        t += 2 * BEAT

    L, R = reverb(L, sr), reverb(R, sr)
    out = np.stack([L, R], axis=1)
    return (out / np.abs(out).max()).astype(np.float32)
