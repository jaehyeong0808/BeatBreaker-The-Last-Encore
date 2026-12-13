# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Loudness per 4 bars from a downbeat (Blender python: ... --python loudness_bars.py -- file.wav BPM DOWNBEAT)
import sys, wave
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
path, bpm, d0 = a[0], float(a[1]), float(a[2])
w = wave.open(path, "rb")
sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32).reshape(-1, ch).mean(axis=1) / 32768.0
bar = 4 * 60.0 / bpm
t = d0
line = []
while t + 4 * bar < len(x) / sr:
    s = x[int(t * sr):int((t + 4 * bar) * sr)]
    db = 20 * np.log10(np.sqrt((s * s).mean()) + 1e-9)
    line.append("%6.2f:%5.1f" % (t, db))
    t += 4 * bar
for i in range(0, len(line), 6):
    print("LOUD", "  ".join(line[i:i + 6]))
# [AI] 끝
