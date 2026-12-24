#!/usr/bin/env python3
"""Cinematic score, synthesised from scratch (copyright free), one flavour per film.

  python3 score.py <film-dir> --cuts 0,5.1,... --dur 60 --flavor epic|dark|hope|drive|pulse|tender
                   [--key D] [--bpm 88] [--seed 1]

Flavours
  epic    trailer: low strings, piano 8ths, taiko, braams on cuts           (minor)
  dark    thriller: pulsing low synth 16ths, heartbeat kicks, high violin   (minor, slow)
  hope    uplifting: warm strings, rolling piano arpeggios, timpani swells  (major)
  drive   action: staccato string 16ths, taiko and toms, braams            (dorian)
  pulse   hybrid: glassy synth arpeggio, pumping pad, sub drops            (minor)
  tender  emotional: solo piano melody, cello pad, music-box bell         (major, slow)
Writes <film>/audio/music.wav (48 kHz stereo, peak -1 dBFS); mix.mjs masters and ducks it.
"""
import argparse, wave
import numpy as np

SR = 48000
ap = argparse.ArgumentParser()
ap.add_argument('film')
ap.add_argument('--cuts', required=True)
ap.add_argument('--dur', type=float, required=True)
ap.add_argument('--flavor', default='epic')
ap.add_argument('--key', default='D')
ap.add_argument('--bpm', type=float, default=88)
ap.add_argument('--seed', type=int, default=1)
a = ap.parse_args()
FL = a.flavor
rng = np.random.default_rng(a.seed)
cuts = [float(x) for x in a.cuts.split(',')]
N = int(SR * (a.dur + 0.05))
t = np.arange(N) / SR

NOTES = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
root = NOTES[a.key] + 36
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
MIN, MAJ = [0, 3, 7], [0, 4, 7]
PROGS = {
    'minor': [(0, MIN), (8, MAJ), (3, MAJ), (10, MAJ)],          # i VI III VII
    'major': [(0, MAJ), (7, MAJ), (9, MIN), (5, MAJ)],           # I V vi IV
    'dorian': [(0, MIN), (5, MAJ), (0, MIN), (10, MAJ)],         # i IV i VII
    'dark': [(0, MIN), (1, MAJ), (0, MIN), (8, MAJ)],            # i bII i VI
}
PROG = PROGS[{'epic': 'minor', 'dark': 'dark', 'hope': 'major', 'drive': 'dorian', 'pulse': 'minor', 'tender': 'major'}[FL]]
beat = 60 / a.bpm
bar = beat * 4
chord_len = bar * (1 if FL in ('drive', 'pulse') else 2)
chord_at = lambda x: PROG[int(max(x, 0) / chord_len) % 4]


def spec_filter(x, fn):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * fn(f), len(x))
lowpass = lambda x, fc, o=2: spec_filter(x, lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * o)))
highpass = lambda x, fc, o=2: spec_filter(x, lambda f: 1 - 1 / np.sqrt(1 + (f / max(fc, 1)) ** (2 * o)))
saw = lambda f, tt, ph=0.0: 2 * ((f * tt + ph) % 1.0) - 1
norm = lambda x: x / max(np.abs(x).max(), 1e-9)


def reverb(x, secs=2.8, seed=0):
    r = np.random.default_rng(seed); n = int(SR * secs)
    ir = lowpass(r.standard_normal(n) * np.exp(-np.arange(n) / (SR * secs / 6.5)), 5000)
    ir /= np.sqrt(np.sum(ir ** 2)); L = len(x) + n
    return np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]


def place(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf) or i + len(sig) <= 0: return
    s0 = max(0, -i); j = min(len(buf), i + len(sig))
    buf[max(i, 0):j] += sig[s0:s0 + j - max(i, 0)]


end_t = cuts[-1]
first = cuts[1] if len(cuts) > 1 else 2.0
soft_open = FL in ('hope', 'tender', 'dark')
inten = np.interp(t, [0, first, end_t * 0.55, end_t - 0.2, end_t + 0.5, a.dur],
                  [0.35 if soft_open else 0.6, 0.6 if soft_open else 0.75, 0.85, 1.0, 0.75, 0.0])
L = np.zeros(N); R = np.zeros(N)
def add(sig, gl, gr=None, curve=True):
    global L, R
    c = inten if curve else 1
    L += gl * sig * c; R += (gl if gr is None else gr) * sig * c

# ---------------------------------------------------------------- pad (strings / cello / synth)
def pad(cut_hz, gain, octave=0, voices_sel=None, wave_fn='saw', attack=0.9):
    outL = np.zeros(N); outR = np.zeros(N)
    for c in range(int(np.ceil(a.dur / chord_len)) + 1):
        deg, tri = PROG[c % 4]; t0 = c * chord_len
        seg = int((chord_len + 1.5) * SR); tt = np.arange(seg) / SR
        env = np.minimum(1, tt / attack) * np.clip((chord_len + 1.5 - tt) / 1.5, 0, 1)
        base = root + deg + octave
        voices = voices_sel or [(-12, 0.55), (tri[0], 0.5), (tri[1] + 12, 0.33), (tri[2] + 12, 0.33)]
        for side, out in ((0, outL), (1, outR)):
            acc = np.zeros(seg)
            for iv, g in voices:
                for d in (-0.07, 0.0, 0.08):
                    det = 2 ** ((d + (0.03 if side else -0.03)) / 12)
                    if wave_fn == 'saw': acc += g * saw(hz(base + iv) * det, tt, rng.random())
                    else: acc += g * np.sin(2 * np.pi * hz(base + iv) * det * tt + rng.random() * 6)
            place(out, acc * env, t0)
    vib = 1 + 0.12 * np.sin(2 * np.pi * 0.21 * t)
    outL = highpass(lowpass(outL, cut_hz), 45) * vib; outR = highpass(lowpass(outR, cut_hz), 45) * vib
    pk = max(np.abs(outL).max(), 1e-9)
    L[:] += gain * outL / pk * (0.6 + 0.4 * inten); R[:] += gain * outR / pk * (0.6 + 0.4 * inten)

# ---------------------------------------------------------------- tuned voices
def piano_note(f, dl=1.2, decay=4.5):
    tt = np.arange(int(dl * SR)) / SR
    n = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(6 * np.pi * f * tt) + 0.05 * np.sin(8 * np.pi * f * tt)
    return n * np.exp(-tt * decay) * np.minimum(1, tt / 0.004)

def pluck(f, dl=0.35):
    tt = np.arange(int(dl * SR)) / SR
    s = saw(f, tt) * 0.6 + np.sin(2 * np.pi * f * 2 * tt) * 0.3
    return lowpass(s * np.exp(-tt * 12), 3800) * np.minimum(1, tt / 0.002)

def staccato(f, dl=0.16):
    tt = np.arange(int(dl * SR)) / SR
    s = sum(saw(f * 2 ** (d / 1200), tt, rng.random()) for d in (-8, 0, 9))
    return lowpass(s * np.exp(-tt * 18) * np.minimum(1, tt / 0.006), 2600)

def bell(f, dl=1.6):
    tt = np.arange(int(dl * SR)) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 4)) * np.exp(-tt * 2.8) * np.minimum(1, tt / 0.002)

def seq(fn, step, pattern, octave, start, end, accent=(1.0, 0.7), tone_fn=None):
    buf = np.zeros(N)
    for k in range(int((end - start) / step)):
        at = start + k * step
        deg, tri = chord_at(at)
        tones = tone_fn(deg, tri) if tone_fn else [root + deg + octave + tri[0], root + deg + octave + tri[1], root + deg + octave + tri[2], root + deg + octave + 12]
        place(buf, fn(hz(tones[pattern[k % len(pattern)] % len(tones)])) * accent[k % len(accent)], at)
    return norm(buf)

# ---------------------------------------------------------------- percussion
def taiko(big=1.0):
    tt = np.arange(int(0.9 * SR)) / SR; f = 52 + 85 * np.exp(-tt * 28)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6.5) + lowpass(rng.standard_normal(len(tt)), 1800) * np.exp(-tt * 40) * 0.6) * big

def tom():
    tt = np.arange(int(0.45 * SR)) / SR; f = 95 + 120 * np.exp(-tt * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 11) + lowpass(rng.standard_normal(len(tt)), 2500) * np.exp(-tt * 50) * 0.4

def kick_soft():
    tt = np.arange(int(0.5 * SR)) / SR; f = 45 + 50 * np.exp(-tt * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)

def timpani():
    tt = np.arange(int(2.0 * SR)) / SR
    roll = sum(np.sin(2 * np.pi * hz(root) * tt * (1 + 0.003 * j)) for j in range(3))
    return roll * np.minimum(1, tt / 1.2) * np.exp(-np.maximum(tt - 1.2, 0) * 6) * (1 + 0.3 * np.sin(2 * np.pi * 16 * tt))

def drums_pattern(kind, start, end):
    buf = np.zeros(N)
    for k in range(int((end - start) / beat)):
        at = start + k * beat; b = k % 8
        if kind == 'taiko':
            if b in (0, 3, 4): place(buf, taiko(1.0 if b == 0 else 0.7), at)
            if b == 7:
                for j in range(3): place(buf, tom() * (0.4 + 0.15 * j), at + j * beat / 3)
        elif kind == 'action':
            if b in (0, 2, 4, 6): place(buf, taiko(1.0 if b % 4 == 0 else 0.75), at)
            if b in (3, 7): place(buf, tom() * 0.6, at + beat / 2)
            if b == 7:
                for j in range(4): place(buf, tom() * (0.35 + 0.12 * j), at + j * beat / 4)
        elif kind == 'heartbeat':
            if b % 2 == 0: place(buf, kick_soft(), at); place(buf, kick_soft() * 0.6, at + beat * 0.32)
        elif kind == 'pulse':
            place(buf, kick_soft() * (1.0 if b % 2 == 0 else 0.55), at)
    return norm(buf)

# ---------------------------------------------------------------- cut hits
def braam(dl=2.2):
    tt = np.arange(int(dl * SR)) / SR
    s = sum(saw(hz(root - 12 + d) * (1 + det), tt, rng.random()) for d in (0, 7, 12) for det in (-0.004, 0, 0.005))
    w = np.exp(-tt * 3)
    return (lowpass(s, 260) * (1 - w) + lowpass(s, 1600) * w) * np.minimum(1, tt / 0.04) * np.exp(-tt * 1.6)

def boom(dl=2.0):
    tt = np.arange(int(dl * SR)) / SR; f = 34 + 60 * np.exp(-tt * 9)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.2)

def swell(dl=1.6):
    tt = np.arange(int(dl * SR)) / SR
    s = sum(np.sin(2 * np.pi * hz(root + 12 + d) * tt) for d in (0, 7, 12, 16 if PROG[0][1] == MAJ else 15))
    return s * (tt / dl) ** 2

def riser(dl=1.6):
    tt = np.arange(int(dl * SR)) / SR
    nz = highpass(rng.standard_normal(len(tt)), 300); w = (tt / dl) ** 1.5
    return (lowpass(nz, 700) * (1 - w) + lowpass(nz, 3500) * w) * (tt / dl) ** 3

# ================================================================ arrangement per flavour
if FL == 'epic':
    pad(1400, 0.42)
    p = seq(lambda f: piano_note(f, 0.9, 5.5), beat / 2, [0, 2, 1, 2, 0, 2, 1, 3], 24, first, end_t)
    add(p, 0.16, 0.13); add(reverb(p, 2.2, 11), 0.10, 0.12)
    d = drums_pattern('taiko', first, end_t); add(d, 0.5); add(reverb(d, 1.6, 5), 0.18)
    hit_kind, hit_every = 'braam', 2
elif FL == 'dark':
    pad(700, 0.30, voices_sel=[(-12, 0.6), (0, 0.4), (7, 0.25)])
    hi_v = np.sin(2 * np.pi * hz(root + 31) * t) * (1 + 0.004 * np.sin(2 * np.pi * 5 * t)) * np.interp(t, [0, first, end_t], [0, 0.6, 1])
    add(lowpass(hi_v, 3000), 0.05, 0.06)
    pl = seq(lambda f: pluck(f, 0.22), beat / 4, [0, 0, 1, 0], -12, first, end_t, accent=(1.0, 0.55, 0.7, 0.55))
    add(lowpass(pl, 900), 0.22, 0.2)
    d = drums_pattern('heartbeat', 0.0, end_t); add(d, 0.45); add(reverb(d, 1.4, 3), 0.12)
    hit_kind, hit_every = 'boom', 1
elif FL == 'hope':
    pad(1800, 0.36, attack=1.4)
    p = seq(lambda f: piano_note(f, 1.6, 2.6), beat / 2, [0, 1, 2, 3, 2, 1], 24, 0.4, end_t, accent=(0.9, 0.6, 0.7, 0.6))
    add(p, 0.2, 0.17); add(reverb(p, 3.0, 13), 0.14, 0.16)
    tim = np.zeros(N)
    for c in cuts[1:]: place(tim, timpani() * 0.6, c - 1.2)
    add(norm(tim), 0.28, curve=False)
    hit_kind, hit_every = 'swell', 1
elif FL == 'drive':
    pad(1200, 0.30)
    st = seq(staccato, beat / 4, [0, 0, 1, 0, 2, 0, 1, 0], 12, 0.15, end_t, accent=(1.0, 0.5, 0.75, 0.5))
    add(st, 0.24, 0.22); add(reverb(st, 1.2, 9), 0.08)
    d = drums_pattern('action', 0.15, end_t); add(d, 0.52); add(reverb(d, 1.4, 4), 0.16)
    hit_kind, hit_every = 'braam', 1
elif FL == 'pulse':
    pump = 0.55 + 0.45 * np.minimum(1, ((t % beat) / (beat * 0.6)))
    before = len(L)
    Lp = L.copy(); Rp = R.copy()
    pad(2200, 0.34, voices_sel=[(-12, 0.5), (tri := 0, 0.4), (7, 0.35), (12, 0.3), (19, 0.2)])
    L[:] = Lp + (L - Lp) * pump; R[:] = Rp + (R - Rp) * pump
    arp = seq(lambda f: pluck(f, 0.3), beat / 4, [0, 1, 2, 3, 2, 1, 3, 2], 24, 0.15, end_t, accent=(1.0, 0.6, 0.8, 0.6))
    add(arp, 0.17, 0.2); add(reverb(arp, 1.8, 21), 0.1)
    d = drums_pattern('pulse', first, end_t); add(d, 0.48)
    hit_kind, hit_every = 'braam', 2
elif FL == 'tender':
    pad(900, 0.28, octave=-12, voices_sel=[(0, 0.6), (7, 0.4), (12, 0.25)], wave_fn='saw', attack=1.6)
    mel = np.zeros(N); step = beat
    shape = [2, 1, 0, 1, 2, 2, 2, -1, 1, 1, 1, -1, 2, 3, 3, -1]
    for k in range(int((end_t - 0.3) / step)):
        at = 0.3 + k * step; deg, tri = chord_at(at); s = shape[k % len(shape)]
        if s < 0: continue
        tones = [root + deg + 36 + tri[0], root + deg + 36 + tri[1], root + deg + 36 + tri[2], root + deg + 48]
        place(mel, piano_note(hz(tones[s]), 2.0, 2.2) * (1.0 if k % 4 == 0 else 0.75), at)
        if k % 4 == 0: place(mel, piano_note(hz(root + deg + 12), 2.0, 1.8) * 0.6, at)
    mel = norm(mel); add(mel, 0.24, 0.2); add(reverb(mel, 3.2, 17), 0.16, 0.18)
    bl = np.zeros(N)
    for c in cuts[1:]: place(bl, bell(hz(root + 48 + chord_at(c)[0])), c)
    add(norm(bl), 0.06, 0.08)
    hit_kind, hit_every = 'swell', 1

# cut hits and risers
hits = np.zeros(N)
for i, c in enumerate(cuts):
    big = i in (0, 1, len(cuts) - 1)
    if hit_kind == 'swell':
        if i: place(hits, swell() * (0.8 if big else 0.5), c - 1.6)
        if big: place(hits, boom() * 0.6, max(c, 0.02))
        continue
    place(hits, boom() * (1.0 if big else 0.6), max(c, 0.02))
    if hit_kind == 'braam' and (big or i % hit_every == 0):
        place(hits, braam() * (0.75 if big else 0.4), max(c, 0.02))
hits = norm(hits)
add(hits, 0.5 if hit_kind != 'swell' else 0.18, curve=False); add(reverb(hits, 3.2, 7), 0.22 if hit_kind != 'swell' else 0.1, curve=False)
if FL not in ('tender', 'hope'):
    rs = np.zeros(N)
    for c in [first, end_t]: place(rs, riser(), c - 1.6)
    add(norm(rs), 0.07, curve=False)

fade = np.interp(t, [0, 0.05, a.dur - 1.4, a.dur], [0, 1, 1, 0])
st = np.stack([L * fade, R * fade], 1)
st /= np.abs(st).max() / 10 ** (-1 / 20)
with wave.open(f'{a.film}/audio/music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
print('wrote', f'{a.film}/audio/music.wav', FL, f'{a.dur}s', 'cuts', len(cuts))
