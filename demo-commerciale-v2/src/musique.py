"""Musique d'accompagnement générée par programme (aucun échantillon externe, donc aucun droit à gérer).

Version 2, plus rythmée, construite sur la journée d'Amine :
- accroche et constat : tic-tac d'horloge et nappe mineure (l'urgence) ;
- révélation : montée de souffle puis impact au moment où « BNI-AI » apparaît, passage en majeur ;
- agents et démonstration : arpège, pulsation grave et charleston discret ;
- bilan d'Amine : la rythmique s'efface (respiration), puis revient sur la valeur ;
- signature : accord final tenu.
"""
import numpy as np
from scipy.signal import lfilter, butter

BPM = 100
BEAT = 60 / BPM
# Tension (si mineur) puis résolution (ré majeur)
MINOR = [[47, 54, 59, 62, 66], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59], [42, 49, 54, 57, 61]]
MAJOR = [[50, 57, 61, 64, 66, 69], [47, 54, 57, 61, 62, 66], [43, 50, 54, 57, 59, 62], [45, 52, 54, 57, 59, 62]]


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
    rng = np.random.default_rng(7)
    bar = 4 * BEAT
    seg = 2 * bar
    drop = starts['revelation'] + 2.4          # « BNI-AI » apparaît à l'écran
    groove_from, groove_to = starts['agents'], starts['valeur'] + 8
    breath_from, breath_to = starts['bilan'], starts['valeur']
    final = starts['signature'] + 1.0

    def add(sig, at, pan=0.0):
        i = int(at * sr)
        if i >= n or i + len(sig) <= 0:
            return
        if i < 0:
            sig, i = sig[-i:], 0
        sig = sig[:n - i]
        L[i:i + len(sig)] += sig * (1 - pan) / 2 * 2 ** .5
        R[i:i + len(sig)] += sig * (1 + pan) / 2 * 2 ** .5

    def groove_gain(t):
        """Rythmique : entrée progressive, effacée pendant le bilan d'Amine, sortie avant la signature."""
        g = min(1.0, (t - groove_from) / 3, (groove_to - t) / 3)
        if breath_from - .3 <= t < breath_to - .2:
            g *= 0.0
        return max(g, 0.0)

    # Nappe : mineure jusqu'à la révélation, majeure ensuite
    t, c = 0.0, 0
    while t < final:
        chords = MINOR if t < drop - .5 else MAJOR
        chord = chords[c % len(chords)]
        dur = min(seg + 1.5, final - t + 1.5, (drop - t + .6) if t < drop - .5 else 99)
        for j, m in enumerate(chord):
            s = tone(hz(m), dur, sr, (1, .3, .12), detune=0.0015 * (j % 3 - 1))
            add(0.045 * s * envelope(len(s), sr, 1.2, 1.2), t, pan=(j / (len(chord) - 1) - .5) * .8)
        if t < drop - .5 and t + seg > drop - .5:
            t, c = drop, 0
        else:
            t += seg; c += 1
    # Accord final tenu (ré majeur 9 ouvert)
    fdur = duration - final + 0.1
    for j, m in enumerate([38, 50, 57, 61, 64, 69, 73]):
        s = tone(hz(m), fdur, sr, (1, .25, .1))
        add(0.05 * s * envelope(len(s), sr, 0.8, 3.0), final, pan=(j / 6 - .5) * .9)

    # Horloge : tic-tac sur chaque temps jusqu'à la révélation
    t, i = 0.4, 0
    while t < drop - .3:
        k = int(0.03 * sr); tt = np.arange(k) / sr
        f = 2600 if i % 2 == 0 else 2050
        s = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 260) + 0.4 * rng.standard_normal(k) * np.exp(-tt * 500)
        add(0.10 * min(1.0, t / 1.5) * s, t, pan=-.15 if i % 2 else .15)
        t += BEAT; i += 1

    # Montée de souffle filtré vers la révélation, puis impact grave
    rise = 2.6
    k = int(rise * sr); tt = np.arange(k) / sr
    b, a = butter(2, [400 / (sr / 2), 6000 / (sr / 2)], btype='band')
    noise = lfilter(b, a, rng.standard_normal(k)) * (tt / rise) ** 2.2
    add(0.09 * noise, drop - rise, pan=0)
    k = int(2.2 * sr); tt = np.arange(k) / sr
    boom = np.sin(2 * np.pi * np.cumsum(48 * (1 + 1.5 * np.exp(-tt * 18))) / sr) * np.exp(-tt * 2.2)
    add(0.55 * boom, drop)

    # Arpège : croches sur l'accord en cours, une octave au-dessus, à partir de la révélation
    t, i = drop, 0
    pattern = [0, 2, 3, 5, 4, 2, 3, 1]
    while t < final - BEAT:
        chord = MAJOR[int((t - drop) // seg) % len(MAJOR)]
        m = chord[pattern[i % 8] % len(chord)] + 12
        s = tone(hz(m), 0.9, sr, (1, .2, .05))
        decay = np.exp(-np.arange(len(s)) / sr * 5.5)
        ramp = min(1.0, (t - drop) / 4)
        add(0.038 * ramp * s * decay * envelope(len(s), sr, 0.004, 0.05), t, pan=0.35 if i % 2 else -0.35)
        t += BEAT / 2; i += 1

    # Pulsation grave sur chaque temps et charleston sur les contretemps
    hb, ha = butter(2, 7000 / (sr / 2), btype='high')
    t = groove_from
    while t < groove_to:
        g = groove_gain(t)
        if g > 0:
            k = int(0.32 * sr); tt = np.arange(k) / sr
            f = 52 * (1 + 1.4 * np.exp(-tt * 32))
            kick = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 10)
            add(0.16 * g * kick, t)
            k = int(0.05 * sr); tt = np.arange(k) / sr
            hat = lfilter(hb, ha, rng.standard_normal(k)) * np.exp(-tt * 90)
            add(0.05 * g * hat, t + BEAT / 2, pan=.3)
        t += BEAT

    L, R = reverb(L, sr), reverb(R, sr)
    out = np.stack([L, R], axis=1)
    return (out / np.abs(out).max()).astype(np.float32)
