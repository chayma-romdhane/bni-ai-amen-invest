"""Construit la chronologie de la vidéo, les sous-titres et la piste audio.

Entrées : src/scenes.json, src/narration.json, build/voix/*.wav (voir voix.ps1)
Sorties : build/timeline.json (lu par render.mjs), build/bni-ai-demo.srt, build/audio.wav
"""
import json
import re
import wave
from pathlib import Path

import numpy as np

from musique import compose

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / 'build'
SR = 48000


def read_wav(path):
    with wave.open(str(path)) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def speech_span(a, threshold=600 / 32768):
    idx = np.where(np.abs(a) > threshold)[0]
    return idx[0] / SR, idx[-1] / SR


def split_best(p, limit):
    """Coupe une phrase trop longue au meilleur endroit : ponctuation proche du milieu, sinon espace."""
    if len(p) <= limit:
        return [p]
    mid = len(p) / 2
    seps = [m.end() for m in re.finditer(r'[,:;—] ', p)]
    fits = [i for i in seps if i - 1 <= limit and len(p) - i <= limit * 1.6]
    if fits:
        cut = min(fits, key=lambda i: abs(i - mid))
    else:
        # À défaut de ponctuation : avant une conjonction ou une préposition, sinon à l'espace le plus central
        words = [m.start() for m in re.finditer(r' (?=(et|pour|puis|avant|avec|sur|dans) )', p) if m.start() <= limit and len(p) - m.start() <= limit]
        spaces = words or [m.start() for m in re.finditer(' ', p)]
        cut = min(spaces, key=lambda i: abs(i - mid))
    return split_best(p[:cut].strip(), limit) + split_best(p[cut:].strip(), limit)


def chunks(text, limit=80):
    """Découpe la narration en sous-titres d'au plus `limit` caractères (deux lignes à l'écran)."""
    out = []
    for sentence in [x.strip() for x in re.split(r'(?<=[.?!…])\s+', text) if x.strip()]:
        out += split_best(sentence, limit)
    merged = []
    for c in out:
        if merged and len(merged[-1]) + len(c) + 1 <= limit and min(len(merged[-1]), len(c)) < 28:
            merged[-1] += ' ' + c
        else:
            merged.append(c)
    return merged


def srt_time(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


def main():
    cfg = json.loads((ROOT / 'src/scenes.json').read_text(encoding='utf-8'))
    narr = {n['id']: n for n in json.loads((ROOT / 'src/narration.json').read_text(encoding='utf-8'))}
    fps, overlap = cfg['fps'], cfg['overlap']

    scenes, subs, t = [], [], 0.0
    voice_track = None
    clips = []
    for s in cfg['scenes']:
        a = read_wav(BUILD / 'voix' / f"{s['voice']}.wav")
        lead, end = speech_span(a)
        start_voice = t + s['voiceAt']
        speech = end - lead
        # Le fichier est placé de sorte que la parole commence exactement à start_voice
        clips.append((start_voice - lead, a))
        # Sous-titres : durée de chaque fragment proportionnelle à sa longueur
        parts = chunks(narr[s['voice']]['text'])
        total_chars = sum(len(p) for p in parts)
        cursor = start_voice
        for p in parts:
            d = speech * len(p) / total_chars
            subs.append({'start': round(cursor, 3), 'end': round(cursor + d + 0.25, 3), 'text': p, 'speaker': narr[s['voice']]['speaker']})
            cursor += d
        # Durée de la scène : celle de la phrase réellement prononcée, plus une respiration (tail)
        dur = s.get('dur') or max(s.get('min', 0), s['voiceAt'] + speech + s['tail'])
        scenes.append({'id': s['id'], 'start': round(t, 3), 'end': round(t + dur, 3),
                       'voiceStart': round(start_voice, 3), 'speech': round(speech, 3), 'text': narr[s['voice']]['text'], 'speaker': narr[s['voice']]['speaker']})
        t += dur - overlap
    duration = round(t + overlap, 3)
    # Les fragments successifs ne se chevauchent pas
    for a, b in zip(subs, subs[1:]):
        a['end'] = min(a['end'], b['start'] - 0.02)

    timeline = {'fps': fps, 'duration': duration, 'frames': int(round(duration * fps)), 'overlap': overlap, 'scenes': scenes, 'subtitles': subs}
    (BUILD / 'timeline.json').write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding='utf-8')
    (BUILD / 'bni-ai-demo.srt').write_text('\n'.join(f"{i}\n{srt_time(x['start'])} --> {srt_time(x['end'])}\n{x['text']}\n" for i, x in enumerate(subs, 1)), encoding='utf-8')

    # ---------------------------------------------------------------- Mixage
    n = int(duration * SR)
    voice = np.zeros(n, np.float32)
    for at, a in clips:
        i = int(at * SR)
        voice[i:i + len(a)] += a[:max(0, n - i)]
    voice *= 0.92 / max(1e-6, np.abs(voice).max())

    music = compose(duration, SR, [(s['start'], s['id']) for s in scenes])  # stéréo (n, 2)
    # Atténuation de la musique pendant la parole (ducking), avec des rampes douces
    active = np.zeros(n, np.float32)
    for s in scenes:
        i0, i1 = int((s['voiceStart'] - 0.25) * SR), int((s['voiceStart'] + s['speech'] + 0.35) * SR)
        active[max(0, i0):min(n, i1)] = 1
    k = int(0.4 * SR)
    smooth = np.convolve(active, np.ones(k, np.float32) / k, mode='same')
    gain = 0.36 - 0.20 * smooth  # musique plus présente qu'en v1, toujours atténuée sous la voix
    # Fondu d'entrée et de sortie de la musique
    fade = np.ones(n, np.float32)
    fi, fo = int(1.5 * SR), int(3.0 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    mix = music * (gain * fade)[:, None] + voice[:, None]
    mix *= 0.95 / np.abs(mix).max()
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(str(BUILD / 'audio.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(f'Durée : {duration:.2f} s, {timeline["frames"]} images, {len(subs)} sous-titres')


if __name__ == '__main__':
    main()
