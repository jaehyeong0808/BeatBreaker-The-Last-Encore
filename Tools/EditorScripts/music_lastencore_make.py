# Blender headless (numpy): the "LAST ENCORE" melody cuts from Exhilarate (Kevin MacLeod, CC BY 4.0), 2026-12-06.
# "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup --python Tools\ZoneA\music_lastencore_make.py -- Tools\Music_wav\Exhilarate.wav <out dir>
# The story: the melody first heard (phone, lobby) is completed at the end (finale ends on its last hit, bar 96).
# Phrase = bars 88-95 of Exhilarate (170 BPM, bar 1 = 1.101 s, bar = 1.41176 s) - the same phrase Act_Melody plays
# before the finale and the finale resolves.
#   Lobby_LastEncoreLoop.wav : bars 88-95 (11.29 s), muffled like an old PA heard through the walls, seamless loop.
#   LastEncore_Phone.wav     : 7.2 s, phone-speaker band, clean ~5 s then the signal breaks up (matches the phone UI:
#                              "오래된 멜로디가 들려온다…" until 5 s, then "신호 손상 / 복원할 수 없는 구간").
import sys, os, wave
import numpy as np

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(dst, exist_ok=True)
w = wave.open(src, "rb")
SR, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32).reshape(-1, ch) / 32768.0
FIRST, BAR = 1.101, 240.0 / 170.0


def seg(b0, b1):
    return x[int((FIRST + b0 * BAR) * SR):int((FIRST + b1 * BAR) * SR)].copy()


def band(y, lo, hi, order_soft=True):
    # FFT band filter with soft (raised-cosine) edges, per channel
    Y = np.fft.rfft(y, axis=0)
    f = np.fft.rfftfreq(len(y), 1.0 / SR)
    g = np.ones_like(f)
    if lo > 0:
        g *= np.clip((f - lo * 0.5) / (lo * 0.5), 0, 1)
    if hi > 0:
        g *= np.clip((hi * 1.6 - f) / (hi * 0.6), 0, 1)
    return np.fft.irfft(Y * g[:, None], n=len(y), axis=0)


def save(path, y):
    y = np.clip(y, -1, 1)
    o = wave.open(path, "wb")
    o.setnchannels(y.shape[1])
    o.setsampwidth(2)
    o.setframerate(SR)
    o.writeframes((y * 32767).astype(np.int16).tobytes())
    o.close()
    print("WROTE", path, "%.2f s" % (len(y) / SR))


# Lobby loop: one extra bar is cut and cross-faded into the start, so the loop point is seamless.
y = seg(88, 96 + 0.06)
L = int(8 * BAR * SR)
xf = len(y) - L
y[:xf] = y[:xf] * np.linspace(0, 1, xf)[:, None] + y[L:L + xf] * np.linspace(1, 0, xf)[:, None]
y = y[:L]
y = band(y, 60, 900)                       # muffled: through walls / a dead PA
y += band(y, 0, 300) * 0.25                # a bit of room boom
y = y / np.max(np.abs(y)) * 0.8
save(os.path.join(dst, "Lobby_LastEncoreLoop.wav"), y)

# Phone: the phrase through a small speaker, then the signal breaks.
T = 7.2
y = seg(88, 88 + T / BAR + 0.01)[:int(T * SR)]
y = band(y, 350, 3400)
mono = y.mean(axis=1)
t = np.arange(len(mono)) / SR
rng = np.random.default_rng(7)
dmg = np.clip((t - 4.6) / 1.2, 0, 1)                 # 0 until 4.6 s, fully damaged by 5.8 s
hiss = rng.normal(0, 1, len(mono)) * 0.06
hiss = np.convolve(hiss, np.ones(4) / 4, mode="same")
# dropouts: 40-120 ms gaps, more of them as the damage grows
gate = np.ones_like(mono)
k = int(4.8 * SR)
while k < len(mono):
    d = dmg[k]
    if rng.random() < 0.35 + 0.5 * d:
        g = int(rng.uniform(0.04, 0.12 + 0.2 * d) * SR)
        gate[k:k + g] = rng.uniform(0.0, 0.25)
    k += int(rng.uniform(0.08, 0.25) * SR)
gate = np.convolve(gate, np.ones(80) / 80, mode="same")
crushed = np.round(mono * 12) / 12                    # bit-crush as it breaks
sig = mono * (1 - dmg) + crushed * dmg
out = sig * (1 - 0.85 * dmg * (1 - gate)) + hiss * (0.25 + 1.2 * dmg)
out *= np.clip((T - t) / 0.35, 0, 1)                  # cut out at the end
out *= np.clip(t / 0.03, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
save(os.path.join(dst, "LastEncore_Phone.wav"), np.stack([out, out], axis=1))
