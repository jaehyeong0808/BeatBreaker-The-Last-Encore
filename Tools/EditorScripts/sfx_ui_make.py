# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, wave, struct, math, random, os
# Makes the title-menu and entrance-door sounds (synthesised here, no outside assets) -> /Game/BeatBreaker/Audio/Sfx.
#   SW_BB_UIMove     menu cursor move: short soft tick
#   SW_BB_UIConfirm  menu confirm: two rising tones
#   SW_BB_DoorPush   heavy entrance door pushed open: latch clack + low thud + long creak
RATE = 44100
OUT = os.path.join(unreal.Paths.project_dir(), "Tools", "Sfx")
os.makedirs(OUT, exist_ok=True)
random.seed(11)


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


def tick():
    n = int(0.06 * RATE)
    out = []
    for i in range(n):
        t = i / RATE
        out.append((math.sin(2 * math.pi * 1900 * t) * 0.5 + math.sin(2 * math.pi * 3800 * t) * 0.2) * math.exp(-t / 0.012))
    return out


def confirm():
    n = int(0.55 * RATE)
    out = []
    for i in range(n):
        t = i / RATE
        a = math.sin(2 * math.pi * 660 * t) * math.exp(-t / 0.09)
        t2 = t - 0.09
        b = math.sin(2 * math.pi * 990 * t2) * math.exp(-t2 / 0.18) if t2 > 0 else 0.0
        shimmer = math.sin(2 * math.pi * 1980 * t2) * 0.25 * math.exp(-t2 / 0.12) if t2 > 0 else 0.0
        fade = min(1.0, (n - i) / (0.02 * RATE))
        out.append((a * 0.8 + b + shimmer) * fade)
    return out


def door():
    n = int(1.6 * RATE)
    out = []
    phase = 0.0
    lp = 0.0
    lp2 = 0.0
    for i in range(n):
        t = i / RATE
        # latch clack at 0, thud at 0.05
        noise = random.uniform(-1, 1)
        clack = noise * math.exp(-t / 0.006) * 0.8
        tt = t - 0.05
        thud = math.sin(2 * math.pi * (55 + 40 * math.exp(-tt / 0.03)) * tt) * math.exp(-tt / 0.16) if tt > 0 else 0.0
        # creak 0.15 .. 1.3 s: sawtooth-ish with wobbling pitch, band-limited
        tc = t - 0.15
        creak = 0.0
        if 0 < tc < 1.15:
            f = 140 + 90 * math.sin(2 * math.pi * 1.3 * tc) + 25 * math.sin(2 * math.pi * 7.0 * tc) + random.uniform(-8, 8)
            phase += f / RATE
            saw = 2.0 * (phase % 1.0) - 1.0
            env = math.sin(math.pi * tc / 1.15) ** 0.7
            creak = saw * env * 0.35
        # low-pass the creak + rumble a bit
        lp += (creak - lp) * 0.18
        rumble = noise * 0.06 * math.exp(-t / 0.5)
        lp2 += (rumble - lp2) * 0.02
        fade = min(1.0, (n - i) / (0.05 * RATE))
        out.append((clack + thud * 1.1 + lp + lp2 * 4) * fade)
    return out


paths = {
    "SW_BB_UIMove": write("SW_BB_UIMove", tick(), 0.45),
    "SW_BB_UIConfirm": write("SW_BB_UIConfirm", confirm(), 0.6),
    "SW_BB_DoorPush": write("SW_BB_DoorPush", door(), 0.8),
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
