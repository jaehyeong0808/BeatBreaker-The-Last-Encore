# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Beat phase of a track with a known BPM (Blender python: blender -b --factory-startup --python beat_phase.py -- file.wav BPM ...)
# Kick band (35-160 Hz) + full-band onset, fine hop (2.9 ms), folded over the whole track modulo one beat.
# The fold peak = where the attacks sit. Run it on tracks whose first beat is known to check the offset of the method.
import sys, wave
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
for i in range(0, len(args), 2):
    path, bpm = args[i], float(args[i + 1])
    w = wave.open(path, "rb")
    sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16 if sw == 2 else np.int32).astype(np.float32).reshape(-1, ch).mean(axis=1)
    hop, win = 128, 1024
    frames = 1 + (len(x) - win) // hop
    fps = sr / hop
    res = {}
    for band, (lo, hi) in (("kick", (35, 160)), ("full", (35, 12000))):
        env = np.zeros(frames, dtype=np.float32)
        freqs = np.fft.rfftfreq(win, 1.0 / sr)
        sel = (freqs >= lo) & (freqs <= hi)
        han = np.hanning(win).astype(np.float32)
        for s in range(0, frames, 4096):
            e = min(frames, s + 4096)
            idx = np.arange(win)[None, :] + hop * np.arange(s, e)[:, None]
            sp = np.abs(np.fft.rfft(x[idx] * han, axis=1))[:, sel]
            env[s:e] = np.log1p(sp).sum(axis=1)
        on = np.maximum(np.diff(env, prepend=env[0]), 0)
        # frame t covers samples [t*hop, t*hop+win): centre time
        t = (np.arange(frames) * hop + win / 2) / sr
        period = 60.0 / bpm
        bins = 200
        ph = ((t % period) / period * bins).astype(int) % bins
        fold = np.bincount(ph, weights=on, minlength=bins)
        fold = np.convolve(np.concatenate([fold[-3:], fold, fold[:3]]), np.ones(5) / 5, mode="same")[3:-3]
        k = int(np.argmax(fold))
        res[band] = (k / bins * period, fold[k] / fold.mean())
    # bar phase: onset energy (full band) around beats 4k+b, b = 0..3, from the kick phase
    period = 60.0 / bpm
    t0 = res["kick"][0]
    full_on = on  # last band computed = full
    tt = (np.arange(frames) * hop + win / 2) / sr
    scores = []
    for b in range(4):
        s = 0.0
        k = 0
        while True:
            c = t0 + (4 * k + b) * period
            if c > tt[-1]:
                break
            j = int((c * sr - win / 2) / hop)
            s += full_on[max(0, j - 3):j + 4].sum()
            k += 1
        scores.append(s)
    best = int(np.argmax(scores))
    print("   bar scores", ["%.0f" % v for v in scores], "-> downbeat at kick + %d beats = %.3f s" % (best, t0 + best * period))
    print("PHASE %-40s %.2f BPM  kick %.3f s (x%.1f)  full %.3f s (x%.1f)" % (path.split("\\")[-1], bpm, res["kick"][0], res["kick"][1], res["full"][0], res["full"][1]))
# [AI] 끝
