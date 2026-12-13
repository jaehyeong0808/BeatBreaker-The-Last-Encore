# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, wave, struct, math, random, os
# Makes the beat-hit sounds (synthesised here, no outside assets) and imports them to /Game/BeatBreaker/Audio/Sfx.
#   SW_BB_Hit      PERFECT / GOOD: low thump + snap ("타격음")
#   SW_BB_HitSoft  MISS: short soft tap
RATE = 44100
OUT = os.path.join(unreal.Paths.project_dir(), "Tools", "Sfx")
os.makedirs(OUT, exist_ok=True)
random.seed(7)

def write(name, samples):
    peak = max(1e-6, max(abs(s) for s in samples))
    gain = 0.7 / peak
    path = os.path.join(OUT, name + ".wav")
    w = wave.open(path, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * gain)) * 32767)) for s in samples))
    w.close()
    return path

def hit(dur, f0, f1, body_tau, click_tau, snap_tau, snap_amt, body_amt=1.0):
    n = int(dur * RATE)
    out = []
    phase = 0.0
    prev_noise = 0.0
    for i in range(n):
        t = i / RATE
        f = f1 + (f0 - f1) * math.exp(-t / 0.035)        # pitch drops fast: punchy
        phase += 2 * math.pi * f / RATE
        body = math.sin(phase) * math.exp(-t / body_tau) * body_amt
        noise = random.uniform(-1, 1)
        hp = noise - prev_noise                               # crude high-pass for the snap
        prev_noise = noise
        click = noise * math.exp(-t / click_tau) * 0.6
        snap = hp * math.exp(-t / snap_tau) * snap_amt
        fade = min(1.0, (n - i) / (0.01 * RATE))
        out.append((body + click + snap) * fade)
    return out

paths = {
    "SW_BB_Hit": write("SW_BB_Hit", hit(0.30, 170.0, 52.0, 0.085, 0.004, 0.035, 0.45)),
    "SW_BB_HitSoft": write("SW_BB_HitSoft", hit(0.14, 240.0, 130.0, 0.03, 0.003, 0.012, 0.15, 0.5)),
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
