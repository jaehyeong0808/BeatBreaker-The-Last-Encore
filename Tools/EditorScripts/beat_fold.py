# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Precise beat phase by epoch folding (Blender python): -- file.wav bpm [file.wav bpm ...]
# Low-pass (kick) envelope at 1 ms, folded modulo the beat period over the whole track.
# Prints the attack time (50% rise before the folded peak) of the first beat, for beat-clock FirstBeat.
import sys, wave
import numpy as np
args = sys.argv[sys.argv.index("--") + 1:]
for path, bpm in zip(args[0::2], args[1::2]):
    bpm = float(bpm)
    w = wave.open(path, "rb")
    sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32).reshape(-1, ch).mean(axis=1)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    for name, lo, hi in (("kick", 30, 150), ("full", 30, 8000)):
        Y = X * ((f > lo) & (f < hi))
        y = np.abs(np.fft.irfft(Y, len(x)))
        ms = sr // 1000
        env = y[: len(y) // ms * ms].reshape(-1, ms).mean(axis=1)  # 1 ms bins
        period = 60.0 / bpm * 1000.0
        bins = int(round(period))
        fold = np.zeros(bins)
        cnt = np.zeros(bins)
        t = np.arange(len(env))
        ph = (t % period).astype(int) % bins
        np.add.at(fold, ph, env)
        np.add.at(cnt, ph, 1)
        fold /= np.maximum(cnt, 1)
        pk = int(np.argmax(fold))
        base = np.percentile(fold, 10)
        half = base + 0.5 * (fold[pk] - base)
        i = pk
        while fold[(i - 1) % bins] > half and (pk - i) < bins // 2:
            i -= 1
        attack = (i % bins) / 1000.0
        print("FOLD %s %s bpm %.2f period %.4f  peak %.3f  attack %.3f  contrast %.2f" % (path.split("\\")[-1], name, bpm, period / 1000, pk / 1000.0, attack, fold[pk] / max(base, 1e-6)))
# [AI] 끝
