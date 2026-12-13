# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Blender headless (numpy): real punch hits for the fights (2026-12-06).
# "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup --python Tools\ZoneA\sfx_punch_make.py -- <dir with impactPunch_*.wav> <out dir>
# Source: Kenney "Impact Sounds" (CC0), impactPunch_heavy_000-004 / impactPunch_medium_000-004 (ogg -> wav with mp3_to_wav).
# Each recording is cut to start right at its attack (rhythm game: no latency), then a short low thump is layered under it
# so the blow has weight (the recordings are mostly mid / high "slap"), and it is normalised and faded out.
#   SW_BB_PunchH_0..4 : heavy (PERFECT, finishers, counters, break notes, Leon being hit)
#   SW_BB_PunchL_0..4 : medium (GOOD / BAD hits)
import sys, os, wave
import numpy as np

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(dst, exist_ok=True)
SR = 44100


def load(path):
    w = wave.open(path, "rb")
    sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32).reshape(-1, ch).mean(axis=1) / 32768.0
    assert sr == SR
    return x


def thump(n, f0, f1, tau, amp):
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / tau) * amp


def make(path, out, heavy):
    x = load(path)
    pk = np.max(np.abs(x))
    on = int(np.argmax(np.abs(x) > 0.12 * pk))
    x = x[max(0, on - int(0.001 * SR)):]                 # 1 ms before the attack
    n = min(len(x), int((0.42 if heavy else 0.30) * SR))
    x = x[:n] / max(pk, 1e-6)
    body = thump(n, 120.0 if heavy else 160.0, 50.0 if heavy else 75.0, 0.075 if heavy else 0.045, 0.55 if heavy else 0.3)
    y = x + body
    fade = int(0.04 * SR)
    y[-fade:] *= np.linspace(1.0, 0.0, fade)
    y = y / max(np.max(np.abs(y)), 1e-6) * 0.92
    w = wave.open(out, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((y * 32767).astype(np.int16).tobytes())
    w.close()
    print("WROTE %s %.3fs onset %.1f ms" % (os.path.basename(out), n / SR, on / SR * 1000))


for i in range(5):
    make(os.path.join(src, "impactPunch_heavy_%03d.wav" % i), os.path.join(dst, "SW_BB_PunchH_%d.wav" % i), True)
    make(os.path.join(src, "impactPunch_medium_%03d.wav" % i), os.path.join(dst, "SW_BB_PunchL_%d.wav" % i), False)
# [AI] 끝
