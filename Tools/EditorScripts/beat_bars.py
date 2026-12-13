# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Blender headless: per-bar loudness / kick strength on the beat grid, to find the intro, drops and a loop section.
# blender -b --factory-startup --python Tools\ZoneA\beat_bars.py -- file.wav bpm first_beat [bars]
import sys, wave
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
path, bpm, fb = args[0], float(args[1]), float(args[2])
nb = int(args[3]) if len(args) > 3 else 140
w = wave.open(path, "rb")
sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32).reshape(-1, ch).mean(axis=1) / 32768.0
w.close()
p = 60.0 / bpm
out = []
for bar in range(nb):
    s = fb + bar * 4 * p
    if (s + 4 * p) * sr > len(a):
        break
    seg = a[int(s * sr):int((s + 4 * p) * sr)]
    rms = float(np.sqrt((seg ** 2).mean()))
    # kick: low-passed energy in the first 60 ms after each beat vs the middle of the beat
    on = off = 0.0
    for b in range(4):
        t = s + b * p
        x = a[int(t * sr):int((t + 0.06) * sr)]
        y = a[int((t + 0.2 * p) * sr):int((t + 0.2 * p + 0.06) * sr)]
        lp = lambda z: np.convolve(z, np.ones(64) / 64, mode="same")
        on += float(np.abs(lp(x)).mean())
        off += float(np.abs(lp(y)).mean())
    out.append("%3d %6.2fs rms %.3f kick %.2f" % (bar, s, rms, on / (off + 1e-9)))
print("BARS\n" + "\n".join(out))
# [AI] 끝
