# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Blender headless: fine BPM scan by beat clarity (kick energy on the beat vs between beats) for one WAV, over a time range.
# blender -b --factory-startup --python Tools\ZoneA\beat_scan.py -- file.wav [t0 t1]
import sys, wave
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
path = args[0]
t0 = float(args[1]) if len(args) > 1 else 0.0
t1 = float(args[2]) if len(args) > 2 else 1e9
w = wave.open(path, "rb")
sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32).reshape(-1, ch).mean(axis=1)
w.close()
hop, win = 256, 1024
frames = (len(a) - win) // hop
idx = np.arange(win)[None, :] + hop * np.arange(frames)[:, None]
spec = np.abs(np.fft.rfft(a[idx] * np.hanning(win)[None, :], axis=1))
freqs = np.fft.rfftfreq(win, 1.0 / sr)
fps = sr / hop
t = (np.arange(frames) * hop + win / 2) / sr


def onset(lo, hi):
    band = np.log1p(spec[:, (freqs >= lo) & (freqs < hi)].sum(axis=1))
    d = np.maximum(np.diff(band, prepend=band[0]), 0.0)
    return d / (d.max() + 1e-9)


k = onset(35, 120)
m = (t >= t0) & (t <= t1)
tk, kk = t[m], k[m]
res = []
for bpm in np.arange(80.0, 180.0, 0.05):
    p = 60.0 / bpm
    best = (0, 0)
    for ph in np.linspace(0, p, 48, endpoint=False):
        x = ((tk - ph) / p) % 1.0
        on = kk[(x < 0.05) | (x > 0.95)].mean()
        off = kk[(x > 0.2) & (x < 0.8)].mean()
        r = on / (off + 1e-9)
        if r > best[0]:
            best = (r, ph)
    res.append((best[0], bpm, best[1]))
res.sort(reverse=True)
for r, bpm, ph in res[:8]:
    print("SCAN %s bpm %.2f phase %.3f clarity %.2f" % (path.split("\\")[-1], bpm, ph, r))
# [AI] 끝
