"""Synthesize the soundtrack for the motion video (no samples or network needed).
usage: python3 soundtrack.py <out.wav> [out.mp3]
Cue times below match the default CONFIG timings in assets/motion_template.html.
If you change scene timings there, shift the matching place(...) times here.
Needs: numpy, scipy, ffmpeg (for loudness normalization and mp3)."""
import sys, subprocess, os
OUT_WAV = sys.argv[1] + ".raw.wav"
"""Score + SFX for the skill-tree video. Timeline matches film.py / film_land.py."""
import numpy as np, wave
from scipy import signal

SR = 44100
DUR = 57.6
N = int(SR * DUR)
rng = np.random.default_rng(11)
t_all = np.arange(N) / SR

def buf(): return np.zeros((N, 2))
MUS, SFX = buf(), buf()

def place(bus, sig, t0, gain=1.0, pan=0.0):
    if sig.ndim == 1: sig = np.stack([sig, sig], 1)
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    lg, rg = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    bus[i:j, 0] += sig[: j - i, 0] * gain * lg * 1.414
    bus[i:j, 1] += sig[: j - i, 1] * gain * rg * 1.414

def adsr(n, a, d, s, r):
    t = np.arange(n) / SR; T = n / SR
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip((T - t) / max(r, 1e-4), 0, 1)
    return e * rel

def lp(x, fc, order=2):
    sos = signal.butter(order, min(fc, SR * 0.45), "low", fs=SR, output="sos"); return signal.sosfilt(sos, x, axis=0)
def hp(x, fc, order=2):
    sos = signal.butter(order, fc, "high", fs=SR, output="sos"); return signal.sosfilt(sos, x, axis=0)
def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], "band", fs=SR, output="sos"); return signal.sosfilt(sos, x, axis=0)

def note(name):
    names = {"C":0,"C#":1,"Db":1,"D":2,"Eb":3,"E":4,"F":5,"F#":6,"G":7,"Ab":8,"A":9,"Bb":10,"B":11}
    p, o = name[:-1], int(name[-1]); return 440 * 2 ** ((names[p] + 12 * (o + 1) - 69) / 12)

# ---------------- instruments ----------------
def saw_pad(freqs, dur, a=1.2, r=1.5, cutoff=1400, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for f in freqs:
        for ch, det in ((0, -0.006), (1, 0.006)):
            for d2 in (0, 0.0035):
                ph = rng.random()
                out[:, ch] += signal.sawtooth(2 * np.pi * f * (1 + det + d2) * t + ph * 6.28)
    out = lp(out, cutoff, 2) * adsr(n, a, 2, 1, r)[:, None]
    return out * gain / (len(freqs) * 2)

def choir(freqs, dur, a=1.5, r=1.8, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; src = np.zeros((n, 2))
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
    for f in freqs:
        for ch in (0, 1):
            ph = 2 * np.pi * np.cumsum(f * vib * (1 + (ch - .5) * .008)) / SR
            src[:, ch] += signal.sawtooth(ph + rng.random() * 6)
    out = 0.9 * bp(src, 600, 900) + 0.5 * bp(src, 1050, 1350) + 0.15 * bp(src, 2400, 2900)
    return out * adsr(n, a, 2, 1, r)[:, None] * gain / len(freqs)

def harp(f, dur=2.2, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k in range(1, 12):
        s += np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.6 + k * 0.9)) / k ** 1.1
    s *= np.minimum(1, t / 0.002)
    return s * gain

def bell(f, dur=3.0, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for ratio, amp, dec in ((1, 1, 1.2), (2.0, .55, 1.8), (2.76, .5, 2.5), (5.4, .3, 4), (8.93, .18, 6), (11.3, .1, 8)):
        s += amp * np.sin(2 * np.pi * f * ratio * t + rng.random()) * np.exp(-t * dec)
    return s * np.minimum(1, t / 0.001) * gain * 0.4

def taiko(dur=1.4, f0=110, f1=48, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 18)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    skin = lp(rng.standard_normal(n), 1800) * np.exp(-t * 35) * 0.6
    return np.tanh((body + skin) * 1.6) * gain

def tom(f0=180, gain=1.0):
    return taiko(0.6, f0, f0 * 0.55, gain) * 0.7

def sub_boom(dur=2.5, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 32 + 60 * np.exp(-t * 3)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6) * gain

def cymbal_swell(dur=1.6, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    x = hp(rng.standard_normal((n, 2)), 5000) * ((t / dur) ** 2.5)[:, None]
    return x * gain * 0.6

def riser(dur=3.0, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    noise = rng.standard_normal((n, 2))
    # step through bands to fake a sweep
    out = np.zeros((n, 2)); segs = 24
    for s in range(segs):
        a, b = int(n * s / segs), int(n * (s + 1) / segs)
        fc = 300 * (12000 / 300) ** (s / segs)
        seg = bp(noise[max(0, a - 2000):b], fc * 0.7, min(fc * 1.4, 20000))[-(b - a):]
        out[a:b] = seg
    tone = signal.sawtooth(2 * np.pi * np.cumsum(110 * 2 ** (k * 2)) / SR) * 0.15
    out += lp(tone, 3000)[:, None]
    return out * (k ** 2)[:, None] * gain

def impact(gain=1.0):
    a = taiko(2.0, 95, 40, 1.0); b = sub_boom(3.0, 0.9)
    n = max(len(a), len(b)); s = np.zeros(n); s[: len(a)] += a; s[: len(b)] += b
    crash = hp(rng.standard_normal(int(2.5 * SR)), 3500) * np.exp(-np.arange(int(2.5 * SR)) / SR * 2.2) * 0.35
    out = np.stack([s, s], 1); out[: len(crash), 0] += crash; out[: len(crash), 1] += np.roll(crash, 300)
    return out * gain

# ---------------- SFX ----------------
def whoosh(dur=1.0, pan_from=-0.7, pan_to=0.7, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    nz = rng.standard_normal(n)
    lo = lp(nz, 900); mid = bp(nz, 900, 4000)
    shape = np.sin(np.pi * k) ** 3
    s = (lo * 0.9 + mid * 0.5 * shape) * shape
    pan = pan_from + (pan_to - pan_from) * k
    out = np.stack([s * np.cos((pan + 1) * np.pi / 4), s * np.sin((pan + 1) * np.pi / 4)], 1) * 1.6
    return out * gain

def key_click():
    n = int(0.05 * SR); t = np.arange(n) / SR
    click = hp(rng.standard_normal(n), 2500) * np.exp(-t * 900)
    thock = np.sin(2 * np.pi * rng.uniform(150, 210) * t) * np.exp(-t * 90) * 0.6
    return (click * 0.7 + thock) * rng.uniform(0.6, 1.0)

def allocate_chink(pitch=1.0, gain=1.0):
    n = int(1.8 * SR); t = np.arange(n) / SR; s = np.zeros(n)
    base = 1568 * pitch
    for ratio, amp, dec in ((1, 1, 5), (1.505, .7, 7), (2.12, .5, 9), (2.98, .35, 12), (4.07, .2, 16)):
        s += amp * np.sin(2 * np.pi * base * ratio * t) * np.exp(-t * dec)
    hit = hp(rng.standard_normal(n), 4000) * np.exp(-t * 160) * 0.8
    thunk = np.sin(2 * np.pi * 120 * t) * np.exp(-t * 30) * 0.9
    glow = bell(base / 2, 1.8, 0.6)
    return (s * 0.5 + hit + thunk + glow[:n]) * gain

def refund_sfx(gain=1.0):
    fwd = allocate_chink(0.75, 1.0)[: int(0.9 * SR)]
    rev = fwd[::-1] * np.linspace(0, 1, len(fwd)) ** 0.5
    n = int(0.8 * SR); t = np.arange(n) / SR
    down = np.sin(2 * np.pi * np.cumsum(880 * 2 ** (-t * 2.2)) / SR) * np.exp(-t * 4) * 0.35
    out = np.zeros(len(rev) + n); out[: len(rev)] += rev * 0.6; out[len(rev) - int(.05 * SR): len(rev) - int(.05 * SR) + n] += down
    return out * gain

def keystone_open(gain=1.0):
    a = bell(note("D3"), 3.5, 1.0); out = np.zeros(int(3.5 * SR)); out[: len(a)] += a
    for i, nn in enumerate(["A5", "D6", "F6"]):
        b = bell(note(nn), 2.0, 0.35); s = int((0.08 + i * 0.07) * SR); out[s: s + len(b)] += b[: len(out) - s]
    sh = hp(rng.standard_normal(len(out)), 7000) * np.exp(-np.arange(len(out)) / SR * 4) * 0.12
    return (out + sh) * gain

def glass_ping(gain=1.0):
    return bell(note("E6"), 1.6, 1.0) * gain

def ui_tick():
    n = int(0.03 * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 3000) * np.exp(-t * 400) * 0.6


CH = {"D":["D3","F#3","A3","D4"],"Bm":["B2","F#3","B3","D4"],"G":["G2","D3","B3","D4"],"A":["A2","E3","A3","C#4"],
      "Em":["E3","G3","B3","E4"],"Dhi":["D3","A3","D4","F#4"]}
def chord(name, t0, dur, pad=1.0, ch=0.0, cutoff=1400, bass=0.22):
    fs=[note(x) for x in CH[name]]
    place(MUS, saw_pad(fs, dur+1.6, a=min(1.0,dur*.4), r=1.6, cutoff=cutoff, gain=pad), t0)
    if ch: place(MUS, choir([f*2 for f in fs[1:]], dur+1.6, gain=ch), t0)
    b=note(CH[name][0][:-1]+"1"); n=int((dur+1)*SR); tt=np.arange(n)/SR
    place(MUS, lp(signal.sawtooth(2*np.pi*b*tt),260)*adsr(n,.4,1,1,1.0)*pad*bass, t0)
def arp(t0, t1, notes, step, gain=.2):
    tt,i=t0,0
    while tt<t1:
        place(MUS, harp(note(notes[i%len(notes)]),2.0,gain), tt, pan=((i%6)-2.5)/4); tt+=step; i+=1
def pulse(t0, t1, g=.3):
    tt,b=t0,0
    while tt<t1:
        place(MUS, taiko(1.0,110,50,g if b%2==0 else g*.65),tt)
        if b%2==1: place(MUS, tom(220,g*.45),tt+BEAT*0.5,pan=.3)
        tt+=BEAT*2; b+=1

# ---- cue times: keep in step with CONFIG in assets/motion_template.html ----
BEAT = 60/96
TZ, S1, S2, S3, TR, DM, S5, S6 = 0.0, 6.6, 10.8, 15.6, 26.6, 35.2, 48.4, 53.4
TYPE_FROM, TYPE_TO = 16.2, 24.0
CALLOUTS = [27.8, 29.6, 31.4, 33.2]
QUESTIONS = [48.9, 50.2, 51.5]

# teaser: start strong on the finished tree
place(MUS, impact(.7), TZ+0.02)
chord("D", TZ, 3.1, pad=.75, ch=.45, cutoff=1700); chord("G", TZ+3.1, 3.5, pad=.75, ch=.5, cutoff=1800)
arp(TZ+.3, S1-.2, ["D5","F#5","A5","F#5","B4","D5"], BEAT/2, .1)
pulse(TZ+BEAT*2, S1-.4, .26)
place(MUS, bell(note("A5"),3,.35), TZ+3.1)
place(MUS, cymbal_swell(1.2,.45), S1-1.2)
# hook
chord("Bm", S1, S2-S1, pad=.5, cutoff=900)
place(MUS, bell(note("D5"),4,.4), S1+.15)
# bubbles
chord("G", S2, 2.4, pad=.55, cutoff=1000); chord("A", S2+2.4, S3-S2-2.4, pad=.55, cutoff=1000)
place(MUS, riser(1.5,.3), S3-1.5); place(MUS, cymbal_swell(1.5,.5), S3-1.5)
# prompt
place(MUS, taiko(1.4,90,42,.45), S3)
for k,(c,notes) in enumerate([("D",["D4","F#4","A4","D5","A4","F#4"]),("Bm",["B3","D4","F#4","B4","F#4","D4"]),
                              ("G",["G3","B3","D4","G4","D4","B3"]),("A",["A3","C#4","E4","A4","E4","C#4"])]):
    a=S3+k*2.75; chord(c,a,2.75,pad=.55,ch=.15,cutoff=1100); arp(a,a+2.75,notes,BEAT/2,.17)
place(MUS, riser(1.8,.45), TR-1.8); place(MUS, cymbal_swell(1.8,.6), TR-1.8)
# explainer tree
place(MUS, impact(.85), TR)
for k,c in enumerate(["G","D","A","Bm"]): chord(c, TR+k*2.15, 2.15, pad=.8, ch=.5, cutoff=1900)
tt,b=TR+BEAT*2,0
while tt<DM-.4:
    place(MUS, taiko(1.2,105,46,.42 if b%2==0 else .28),tt)
    if b%4==3: place(MUS, tom(200,.22),tt+BEAT,pan=.4)
    tt+=BEAT*2; b+=1
# real-tree walkthrough
place(MUS, impact(.6), DM)
for k,c in enumerate(["G","D","A","Bm","G","D"]): chord(c, DM+k*2.2, 2.2, pad=.7, ch=.35, cutoff=1700)
arp(DM+.2, DM+13.0, ["D5","F#5","A5","F#5","B4","D5"], BEAT/2, .1)
pulse(DM+BEAT*2, DM+12.8, .3)
place(MUS, cymbal_swell(1.4,.5), DM+11.8)
# questions
chord("G", S5, 2.5, pad=.6, ch=.4, cutoff=1300); chord("A", S5+2.5, 2.5, pad=.6, ch=.4, cutoff=1300)
arp(S5, S6-.2, ["D5","A4","F#4","A4"], BEAT, .12)
place(MUS, cymbal_swell(1.2,.45), S6-1.2)
# resolve
place(MUS, taiko(2.0,90,38,.55), S6); chord("Dhi", S6, 3.6, pad=.65, ch=.55, cutoff=1600)
for i,nn in enumerate(["D5","F#5","A5","D6"]): place(MUS, bell(note(nn),4,.3), S6+.1+i*.12, pan=(i-1.5)/3)

# ---- SFX ----
place(SFX, sub_boom(2.5,.4), 0.02)
place(SFX, whoosh(2.4,-.5,.5,.35), 0.3)
place(SFX, glass_ping(.4), 3.1); place(SFX, ui_tick(), 3.1, .6)
place(SFX, whoosh(1.2,.5,-.5,.6), S1-0.5)
for i in range(8):
    at=S2+0.25+i*0.42
    place(SFX, harp(note(["D5","E5","F#5","A5","B5","D6","E6","F#6"][i]),1.0,.6), at, pan=(-.5 if i%2==0 else .5))
    place(SFX, ui_tick(), at, .5, (-.4 if i%2==0 else .4))
place(SFX, whoosh(1.4,.6,-.1,.6), S3-1.5)
place(SFX, bell(note("A5"),2.0,.5), S3-0.3)
place(SFX, whoosh(1.0,-.6,.6,.6), S3-0.2)
tt=TYPE_FROM
while tt<TYPE_TO:
    place(SFX, key_click(), tt, .33, rng.uniform(-.35,.35)); tt+=rng.uniform(.05,.11)
place(SFX, key_click(), TYPE_TO+.05, .6); place(SFX, glass_ping(.35), TYPE_TO+.35)
place(SFX, whoosh(1.4,.5,-.5,.7), TR-0.6)
for i in range(16): place(SFX, allocate_chink(.6*(1.06**i),.22), TR+.15+i*.1, pan=((i*5)%9-4)/5)
for i in range(8): place(SFX, ui_tick(), TR+1.4+i*.06, .35, ((i*3)%7-3)/4)
for at,kind in zip(CALLOUTS, "snkr"):
    place(SFX, ui_tick(), at, .5)
    if kind=="k": place(SFX, keystone_open(.4), at)
    else: place(SFX, bell(note({"s":"E6","n":"G6","r":"B6"}[kind]),1.6,.45), at)
place(SFX, whoosh(1.2,.5,-.5,.6), DM-0.4)
for c0 in (0.9,6.3,9.9,12.1): place(SFX, whoosh(1.3,-.4,.4,.45), DM+c0)
place(SFX, bell(note("E6"),1.6,.35), DM+2.6); place(SFX, ui_tick(), DM+2.6, .5)
place(SFX, keystone_open(.35), DM+4.8); place(SFX, keystone_open(.3), DM+7.8)
for c0 in (9.0,9.7,11.1,11.8): place(SFX, ui_tick(), DM+c0, .8)
place(SFX, refund_sfx(.7), DM+9.0, pan=-.2)
place(SFX, glass_ping(.35), DM+9.3)
for i,c0 in enumerate((9.7,11.1,11.8)): place(SFX, allocate_chink(1.0*1.12**i,.6), DM+c0, pan=(i-1)*.3)
place(SFX, whoosh(1.2,-.5,.5,.6), S5-0.4)
for at,nn in zip(QUESTIONS, ["F#5","A5","D6"]): place(SFX, bell(note(nn),2.2,.45), at)
place(SFX, whoosh(1.2,.5,-.5,.6), S6-0.4)
place(SFX, glass_ping(.4), S6+1.65)

def reverb(x, secs=2.8, wet=0.3, damp=6000):
    n = int(secs * SR); t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-t * (6.9 / secs))[:, None]
    ir = lp(ir, damp); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
    y = np.stack([signal.fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1)
    return x * (1 - wet) + y * wet * 3.0


MUS = hp(MUS, 40, 2)
MUS = reverb(MUS, 3.2, 0.38, 5000)
SFX = reverb(SFX, 2.2, 0.24, 7000)
env = np.abs(SFX).max(1); env = lp(env, 8, 1); duck = 1 - 0.3*np.clip(env/(env.max()+1e-9)*3,0,1)
mix = MUS*0.6*duck[:,None] + SFX*0.85
mix = np.tanh(mix/(np.abs(mix).max()+1e-9)*1.4)/np.tanh(1.4)
fade = (np.clip(t_all/0.05,0,1)*np.clip((DUR-t_all)/1.4,0,1))[:,None]
mix *= fade*0.9
pcm=(mix*32767).astype(np.int16)
with wave.open(OUT_WAV,"wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")

subprocess.run(["ffmpeg","-y","-loglevel","error","-i",OUT_WAV,"-af","loudnorm=I=-14:TP=-1.0:LRA=9","-ar","44100",sys.argv[1]],check=True)
os.remove(OUT_WAV)
if len(sys.argv) > 2:
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",sys.argv[1],"-c:a","libmp3lame","-b:a","128k",sys.argv[2]],check=True)
print("wrote", sys.argv[1:])
