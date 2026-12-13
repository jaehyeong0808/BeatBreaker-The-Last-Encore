# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# BPM + first beat of a WAV (run with Blender's python: blender -b --factory-startup --python bpm_analyze.py -- file.wav ...)
# Onset envelope (spectral flux) -> autocorrelation tempo (70..180 BPM) -> best phase. Also prints loudness per 8 bars.
import sys, wave
import numpy as np

files = sys.argv[sys.argv.index("--") + 1:]
for path in files:
    w = wave.open(path, "rb")
    sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
    raw = np.frombuffer(w.readframes(n), dtype=np.int16 if sw == 2 else np.int32).astype(np.float32)
    x = raw.reshape(-1, ch).mean(axis=1)
    hop, win = 512, 2048
    frames = 1 + (len(x) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(frames)[:, None]
    spec = np.abs(np.fft.rfft(x[idx] * np.hanning(win), axis=1))
    spec = np.log1p(spec)
    flux = np.maximum(spec[1:] - spec[:-1], 0).sum(axis=1)
    flux = flux - np.convolve(flux, np.ones(16) / 16, mode="same")
    flux = np.maximum(flux, 0)
    fps = sr / hop
    ac = np.correlate(flux, flux, mode="full")[len(flux) - 1:]
    best = None
    for bpm in np.arange(70, 181, 0.05):
        lag = 60.0 * fps / bpm
        score = 0.0
        for k in (1, 2, 4):
            l = lag * k
            i = int(l); f = l - i
            if i + 1 < len(ac):
                score += (ac[i] * (1 - f) + ac[i + 1] * f) / k
        if best is None or score > best[1]:
            best = (bpm, score)
    bpm = best[0]
    # refine: try bpm, bpm*2, bpm/2 within range kept by score above; phase search
    t = np.arange(len(flux)) / fps
    fl = np.maximum.reduce([flux, np.roll(flux, 1), np.roll(flux, -1)])
    def comb(b):
        period = 60.0 / b
        phases = np.linspace(0, period, 120, endpoint=False)
        best_s, best_p = -1, 0
        for ph in phases:
            beats = np.arange(ph, t[-1], period)
            fi = np.clip(np.round(beats * fps).astype(int), 0, len(flux) - 1)
            s = fl[fi].mean()
            if s > best_s:
                best_s, best_p = s, ph
        return best_s, best_p
    cands = []
    for base in (bpm, bpm * 2, bpm / 2):
        if 60 <= base <= 200:
            for b in np.arange(base - 1.0, base + 1.0, 0.02):
                s, p_ = comb(b)
                cands.append((s, b, p_))
    cands.sort(reverse=True)
    for s, b, p_ in cands[:1]:
        pass
    # report best per tempo family
    fams = {}
    for s, b, p_ in cands:
        key = round(b / 10)
        if key not in fams or s > fams[key][0]:
            fams[key] = (s, b, p_)
    for s, b, p_ in sorted(fams.values(), reverse=True)[:3]:
        print("  cand BPM %.2f first beat %.3f score %.1f" % (b, p_, s))
    bpm, ph = cands[0][1], cands[0][2]
    period = 60.0 / bpm
    rms = []
    bar = period * 4
    for b in range(0, int(len(x) / sr / bar), 8):
        s0, s1 = int(b * bar * sr), int((b + 8) * bar * sr)
        seg = x[s0:s1]
        if len(seg):
            rms.append(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-6))
    print("FILE", path.split("\\")[-1], "len %.1fs" % (len(x) / sr), "BPM %.2f" % bpm, "first beat %.3f" % ph)
    print("  loudness per 8 bars:", " ".join("%d" % r for r in rms))
# [AI] 끝
