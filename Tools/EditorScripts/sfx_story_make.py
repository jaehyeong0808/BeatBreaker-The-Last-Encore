# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, wave, struct, math, random, os
# Story sounds (synthesised here, no outside assets) -> /Game/BeatBreaker/Audio/Sfx  (2026-12-11)
#   SW_BB_DoorUnlock    access granted: two short beeps + heavy magnetic lock clunk + air hiss
#   SW_BB_ShutterMove   rolling shutter / sliding door moving: motor hum + slat rattle, ~1.4 s
#   SW_BB_SyncMatch     motion-signal match on the rehearsal screen: rising three-note chime with a data shimmer
#   SW_BB_DataTransfer  file sent to the phone: quick data blips then a done tone, ~1.6 s
#   SW_BB_Alarm         accident-day alarm under the flashback: two-tone siren, ~3 s
RATE = 44100
OUT = os.path.join(unreal.Paths.project_dir(), "Tools", "Sfx")
os.makedirs(OUT, exist_ok=True)
random.seed(23)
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


def fade_tail(out, sec=0.04):
    n = len(out)
    k = int(sec * RATE)
    for i in range(max(0, n - k), n):
        out[i] *= (n - i) / k
    return out


def unlock():
    n = int(1.3 * RATE)
    out = []
    lp = 0.0
    for i in range(n):
        t = i / RATE
        s = 0.0
        for b0 in (0.0, 0.14):   # two beeps
            tb = t - b0
            if 0 <= tb < 0.09:
                s += math.sin(TAU * 1760 * tb) * 0.45 * min(1, tb / 0.004) * min(1, (0.09 - tb) / 0.01)
        tc = t - 0.32   # lock clunk: noise click + low knock
        if tc > 0:
            s += random.uniform(-1, 1) * math.exp(-tc / 0.008) * 0.9
            s += math.sin(TAU * (70 + 60 * math.exp(-tc / 0.02)) * tc) * math.exp(-tc / 0.12) * 1.1
        th = t - 0.42   # air hiss
        if th > 0:
            lp += (random.uniform(-1, 1) - lp) * 0.5
            s += lp * 0.18 * math.sin(math.pi * min(1, th / 0.8)) * math.exp(-th / 0.5)
        out.append(s)
    return fade_tail(out)


def shutter():
    n = int(1.5 * RATE)
    out = []
    lp = 0.0
    for i in range(n):
        t = i / RATE
        env = min(1, t / 0.12) * min(1, (1.5 - t) / 0.25)
        hum = (math.sin(TAU * 62 * t) + 0.5 * math.sin(TAU * 124 * t) + 0.25 * math.sin(TAU * 186 * t)) * 0.35
        rattle_rate = 22
        ph = (t * rattle_rate) % 1.0
        rattle = random.uniform(-1, 1) * math.exp(-ph / 0.06) * 0.5
        lp += (rattle - lp) * 0.3
        stop = 0.0
        ts = t - 1.32
        if ts > 0:
            stop = math.sin(TAU * 55 * ts) * math.exp(-ts / 0.08) * 0.9 + random.uniform(-1, 1) * math.exp(-ts / 0.01) * 0.5
        out.append((hum + lp) * env + stop)
    return fade_tail(out)


def sync_match():
    n = int(1.4 * RATE)
    out = []
    notes = [(0.0, 880), (0.09, 1174.7), (0.18, 1760)]
    for i in range(n):
        t = i / RATE
        s = 0.0
        for t0, f in notes:
            tt = t - t0
            if tt > 0:
                s += (math.sin(TAU * f * tt) + 0.3 * math.sin(TAU * 2 * f * tt)) * math.exp(-tt / 0.35) * 0.4
        sh = t - 0.18
        if sh > 0:
            s += math.sin(TAU * (3000 + 900 * math.sin(TAU * 9 * sh)) * sh) * 0.06 * math.exp(-sh / 0.4)
        out.append(s)
    return fade_tail(out)


def transfer():
    n = int(1.7 * RATE)
    out = []
    blips = [(0.05 + k * 0.075, 1400 + 400 * ((k * 7) % 5)) for k in range(16)]
    for i in range(n):
        t = i / RATE
        s = 0.0
        for t0, f in blips:
            tt = t - t0
            if 0 <= tt < 0.035:
                s += math.sin(TAU * f * tt) * 0.3 * min(1, (0.035 - tt) / 0.008)
        td = t - 1.3
        if td > 0:
            s += (math.sin(TAU * 1318.5 * td) + math.sin(TAU * 1975.5 * td) * 0.6) * math.exp(-td / 0.18) * 0.45
        out.append(s)
    return fade_tail(out)


def alarm():
    n = int(3.2 * RATE)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / RATE
        f = 740 if (t % 0.6) < 0.3 else 587
        phase += f / RATE
        sq = 1.0 if (phase % 1.0) < 0.5 else -1.0
        tri = 4 * abs((phase % 1.0) - 0.5) - 1
        env = min(1, t / 0.05) * min(1, (3.2 - t) / 0.4)
        out.append((tri * 0.6 + sq * 0.12) * env)
    return fade_tail(out)


paths = {
    "SW_BB_DoorUnlock": write("SW_BB_DoorUnlock", unlock(), 0.8),
    "SW_BB_ShutterMove": write("SW_BB_ShutterMove", shutter(), 0.6),
    "SW_BB_SyncMatch": write("SW_BB_SyncMatch", sync_match(), 0.6),
    "SW_BB_DataTransfer": write("SW_BB_DataTransfer", transfer(), 0.55),
    "SW_BB_Alarm": write("SW_BB_Alarm", alarm(), 0.35),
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
