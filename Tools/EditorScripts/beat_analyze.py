# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Blender headless: tempo / first-beat / beat-clarity analysis of WAV files (numpy, no extra installs).
# "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup --python Tools\ZoneA\beat_analyze.py -- a.wav b.wav ...
# For each file: BPM (autocorrelation of the kick-band onset envelope), phase of beat 0 (first beat time) and
# "clarity" = how much stronger the onset is on the beat than off it (higher = easier to hear the beat).
import sys, wave
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for path in args:
    w = wave.open(path, "rb")
    sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
    raw = w.readframes(n)
    w.close()
    a = np.frombuffer(raw, dtype=np.int16 if sw == 2 else np.int32).astype(np.float32)
    a = a.reshape(-1, ch).mean(axis=1)
    hop, win = 512, 2048
    frames = (len(a) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(frames)[:, None]
    spec = np.abs(np.fft.rfft(a[idx] * np.hanning(win)[None, :], axis=1))
    freqs = np.fft.rfftfreq(win, 1.0 / sr)
    fps = sr / hop

    def onset(lo, hi):
        band = np.log1p(spec[:, (freqs >= lo) & (freqs < hi)].sum(axis=1))
        d = np.maximum(np.diff(band, prepend=band[0]), 0.0)
        return d / (d.max() + 1e-9)

    kick = onset(30, 160)
    full = onset(30, 8000)
    env = kick + 0.5 * full
    env = env - env.mean()
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    best, bestv = 0, -1e9
    for bpm in np.arange(70.0, 180.0, 0.25):
        lag = 60.0 * fps / bpm
        v = 0.0
        for k in (1, 2, 4):
            l = lag * k
            i0 = int(l)
            if i0 + 1 < len(ac):
                v += ac[i0] * (1 - (l - i0)) + ac[i0 + 1] * (l - i0)
        if v > bestv:
            bestv, best = v, bpm
    period = 60.0 / best
    t = np.arange(len(kick)) / fps
    phases = np.linspace(0, period, 64, endpoint=False)
    scores = []
    for p in phases:
        ph = ((t - p) / period) % 1.0
        near = (ph < 0.06) | (ph > 0.94)
        scores.append(kick[near].mean())
    scores = np.array(scores)
    pbest = phases[int(scores.argmax())]
    ph = ((t - pbest) / period) % 1.0
    on = kick[(ph < 0.06) | (ph > 0.94)].mean()
    off = kick[(ph > 0.3) & (ph < 0.7)].mean()
    half = kick[(ph > 0.44) & (ph < 0.56)].mean()
    # first strong beat after the intro silence
    first = pbest
    while first < 30 and kick[int(first * fps) - 2:int(first * fps) + 3].max(initial=0) < 0.15:
        first += period
    # Folded profile over 2 beats (32 bins) per band: K = kick 35-110 Hz, S = snare/clap 180-350 Hz + 1.5-4 kHz,
    # H = hats 7-12 kHz. Bin 0 = the phase above; bin 16 = one beat later.
    kb = onset(35, 110)
    sb = onset(180, 350) + onset(1500, 4000)
    hb = onset(7000, 12000)
    ph2 = ((t - pbest) / (2 * period)) % 1.0
    bins = np.minimum((ph2 * 32).astype(int), 31)
    for name, e in (("K", kb), ("S", sb), ("H", hb)):
        prof = np.array([e[bins == b].mean() for b in range(32)])
        prof = prof / (prof.max() + 1e-9)
        print("PROF %s %s %s" % (path.split("\\")[-1][:10], name, "".join(" .:-=+*#%@"[min(9, int(v * 9.99))] for v in prof)))
    print("BEAT %s | bpm %.2f | beat %.4fs | phase %.3fs | first strong beat %.3fs | clarity on/off %.2f | offbeat %.2f | len %.1fs" % (
        path.split("\\")[-1], best, period, pbest, first, on / (off + 1e-9), half / (off + 1e-9), len(a) / sr))
# [AI] 끝
