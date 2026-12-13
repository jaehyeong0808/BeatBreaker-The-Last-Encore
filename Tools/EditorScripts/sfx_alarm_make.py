# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, wave, struct, math, random, os
# (2026-12-12) Accident-day alarm for the flashbacks, remade (the old SW_BB_Alarm was a toy-like two-tone beep).
# The accident: the stage control rig failed mid-show in the concert hall. So the sound is what the hall heard:
#   power surge "thunk" + crackle as the rig shorts  ->  PA feedback squeal  ->  the venue's evacuation alarm
#   (slow-whoop sweep through ceiling speakers)  +  flickering mains buzz,  all in a big hall reverb.
# Synthesised here (no outside assets).
#   SW_BB_Alarm      3.6 s  (tutorial flashback, Kane's line)
#   SW_BB_AlarmLong  7.0 s  (cutscene 04: the longer flashback)
# Old file kept in Saved/Backup_20261212_CS04b.
RATE = 44100
OUT = os.path.join(unreal.Paths.project_dir(), "Tools", "Sfx")
os.makedirs(OUT, exist_ok=True)
TAU = 2 * math.pi


def write(name, samples, level=0.7):
    peak = max(1e-6, max(abs(s) for s in samples))
    gain = level / peak
    path = os.path.join(OUT, name + ".wav")
    w = wave.open(path, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * gain)) * 32767)) for s in samples))
    w.close()
    return path


def reverb(x, rt=2.1, wet=0.42):
    # Schroeder hall: 4 parallel combs + 2 allpasses, 18 ms pre-delay.
    n = len(x)
    pre = int(0.018 * RATE)
    combs = [0.0297, 0.0371, 0.0411, 0.0437]
    acc = [0.0] * n
    for d in combs:
        D = int(d * RATE)
        g = 10 ** (-3 * d / rt)
        buf = [0.0] * n
        lp = 0.0
        for i in range(n):
            j = i - D
            fb = buf[j] if j >= 0 else 0.0
            lp += (fb - lp) * 0.45   # darker tail (absorption)
            src = x[i - pre] if i >= pre else 0.0
            buf[i] = src + g * lp
            acc[i] += buf[i]
    for d, g in ((0.005, 0.7), (0.0017, 0.7)):
        D = int(d * RATE)
        y = [0.0] * n
        for i in range(n):
            xd = acc[i - D] if i >= D else 0.0
            yd = y[i - D] if i >= D else 0.0
            y[i] = -g * acc[i] + xd + g * yd
        acc = y
    return [x[i] * (1 - wet * 0.5) + acc[i] * wet * 0.25 for i in range(n)]


def alarm(length, seed):
    random.seed(seed)
    n = int(length * RATE)
    out = [0.0] * n
    # 1. power surge: noise burst + low thunk, then crackle in the first half second
    for i in range(int(0.6 * RATE)):
        t = i / RATE
        s = random.uniform(-1, 1) * math.exp(-t / 0.012) * 1.0
        s += math.sin(TAU * (38 + 50 * math.exp(-t / 0.03)) * t) * math.exp(-t / 0.22) * 1.2
        out[i] += s
    t_c = 0.03
    while t_c < 0.55:
        i0 = int(t_c * RATE)
        amp = random.uniform(0.25, 0.7)
        for k in range(int(0.006 * RATE)):
            if i0 + k < n:
                out[i0 + k] += random.uniform(-1, 1) * amp * math.exp(-k / (0.0015 * RATE))
        t_c += random.uniform(0.015, 0.07)
    # 2. PA feedback squeal (wobbling ~2.6 kHz), rises then dies as the PA cuts
    for i in range(int(1.4 * RATE)):
        t = i / RATE
        env = min(1.0, t / 0.25) * max(0.0, 1.0 - max(0.0, t - 0.45) / 0.9)
        f = 2620 + 40 * math.sin(TAU * 5.5 * t)
        out[i] += math.sin(TAU * f * t + 0.6 * math.sin(TAU * 11 * t)) * env * 0.22
    # 3. evacuation alarm: slow whoop 480 -> 1150 Hz in 0.8 s, 0.22 s gap, horn-like (band-limited saw)
    start = 0.35
    period = 1.02
    ph = 0.0
    lp = 0.0
    hp_prev_in = 0.0
    hp = 0.0
    for i in range(int(start * RATE), n):
        t = i / RATE - start
        c = t % period
        if c < 0.8:
            f = 480 * (1150 / 480) ** (c / 0.8)
            env = min(1.0, c / 0.03) * min(1.0, (0.8 - c) / 0.04)
        else:
            f = 480
            env = 0.0
        ph += f / RATE
        s = 0.0
        for k in range(1, 7):
            s += math.sin(TAU * k * ph) / k
        s *= env * 0.5
        lp += (s - lp) * 0.33           # ceiling speaker: ~3 kHz top
        hp = 0.97 * (hp + lp - hp_prev_in)   # and no low end
        hp_prev_in = lp
        out[i] += hp
    # 4. mains buzz with the lights flickering
    flick = 1.0
    for i in range(n):
        t = i / RATE
        if i % 900 == 0:
            flick = random.choice((1.0, 1.0, 0.6, 0.2, 1.0))
        b = math.sin(TAU * 100 * t) + 0.5 * math.sin(TAU * 200 * t) + 0.3 * math.sin(TAU * 300 * t)
        out[i] += b * 0.05 * flick * min(1.0, t / 0.2)
    out = reverb(out)
    fade = int(0.7 * RATE)
    for i in range(n - fade, n):
        out[i] *= (n - i) / fade
    return out


paths = {
    "SW_BB_Alarm": write("SW_BB_Alarm", alarm(3.6, 31), 0.7),
    "SW_BB_AlarmLong": write("SW_BB_AlarmLong", alarm(7.0, 31), 0.7),
}
tasks = []
for name, path in paths.items():
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", path)
    t.set_editor_property("destination_path", "/Game/BeatBreaker/Audio/Sfx")
    t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for t in tasks:
    print("imported", list(t.get_editor_property("imported_object_paths")))
# [AI] 끝
