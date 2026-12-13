# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, wave, struct, math, random, os
# (2026-12-13) Cutscene 07 (main-stage reunion) sound effects, synthesised here (no outside assets).
#   SW_CS07_StageHum    8 s seamless loop: mains hum of the powered rig + fan hiss + faint transformer buzz
#   SW_CS07_Step        one footstep on the stage deck (low thump + scuff)
#   SW_CS07_SticksDown  two drumsticks laid on the snare (two light wood taps + short snare rattle)
#   SW_CS07_MonitorOn   a monitor switching on (relay click, soft thump, faint rising whine)
#   SW_CS07_EStopTest   emergency-stop test: heavy mushroom button clunk, relay, two-tone alarm beep, reset chime
RATE = 44100
OUT = os.path.join(unreal.Paths.project_dir(), "Tools", "Sfx")
os.makedirs(OUT, exist_ok=True)
TAU = 2 * math.pi
random.seed(7)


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


def lowpass(x, fc):
    a = 1.0 - math.exp(-TAU * fc / RATE)
    y, out = 0.0, []
    for s in x:
        y += a * (s - y)
        out.append(y)
    return out


def highpass(x, fc):
    lp = lowpass(x, fc)
    return [a - b for a, b in zip(x, lp)]


def noise(n):
    return [random.uniform(-1, 1) for _ in range(n)]


def env_exp(n, tau):
    return [math.exp(-i / (tau * RATE)) for i in range(n)]


def mix(dst, src, at, gain=1.0):
    o = int(at * RATE)
    for i, s in enumerate(src):
        if 0 <= o + i < len(dst):
            dst[o + i] += s * gain


def hum(dur):
    n = int(dur * RATE)
    # whole numbers of cycles in 8 s -> the tones loop cleanly
    tones = [(60, 0.55), (120, 0.35), (180, 0.16), (240, 0.06), (300, 0.03)]
    x = [sum(a * math.sin(TAU * f * i / RATE) for f, a in tones) for i in range(n)]
    # slow "breathing" of the transformer (2 cycles per loop)
    x = [s * (0.85 + 0.15 * math.sin(TAU * 0.25 * i / RATE)) for i, s in enumerate(x)]
    fan = lowpass(highpass(noise(n + RATE), 120), 1400)
    # loop the noise: cross-fade its last second into its start
    f = [fan[i] for i in range(n)]
    for i in range(RATE):
        w = i / RATE
        f[i] = fan[i] * w + fan[n + i] * (1 - w)
    return [a * 0.45 + b * 0.9 for a, b in zip(x, f)]


def step():
    n = int(0.32 * RATE)
    th = [math.sin(TAU * (95 - 40 * i / n) * i / RATE) for i in range(n)]
    th = [a * e for a, e in zip(th, env_exp(n, 0.045))]
    sc = lowpass(highpass(noise(n), 400), 3200)
    sc = [a * e for a, e in zip(sc, env_exp(n, 0.03))]
    x = [0.0] * n
    mix(x, th, 0.0, 1.0)
    mix(x, sc, 0.006, 0.35)
    return x


def tap(f0):
    n = int(0.12 * RATE)
    t = [math.sin(TAU * f0 * i / RATE) * 0.6 + math.sin(TAU * f0 * 2.7 * i / RATE) * 0.3 for i in range(n)]
    c = highpass(noise(n), 2000)
    return [(a + b * 0.5) * e for a, b, e in zip(t, c, env_exp(n, 0.018))]


def sticks_down():
    n = int(0.7 * RATE)
    x = [0.0] * n
    mix(x, tap(900), 0.0, 1.0)
    mix(x, tap(1040), 0.11, 0.85)
    rat = lowpass(highpass(noise(int(0.35 * RATE)), 1800), 6000)
    rat = [a * e for a, e in zip(rat, env_exp(len(rat), 0.07))]
    mix(x, rat, 0.005, 0.22)
    mix(x, rat, 0.115, 0.18)
    # a little rolling of the sticks on the head
    roll = lowpass(highpass(noise(int(0.25 * RATE)), 900), 3000)
    roll = [a * (0.5 - 0.5 * math.cos(TAU * i / len(roll))) for i, a in enumerate(roll)]
    mix(x, roll, 0.2, 0.08)
    return x


def monitor_on():
    n = int(1.0 * RATE)
    x = [0.0] * n
    clk = highpass(noise(int(0.01 * RATE)), 2500)
    mix(x, clk, 0.0, 0.9)
    th = [math.sin(TAU * 70 * i / RATE) * math.exp(-i / (0.06 * RATE)) for i in range(int(0.3 * RATE))]
    mix(x, th, 0.01, 0.8)
    m = int(0.8 * RATE)
    wh = [math.sin(TAU * (6000 + 3000 * i / m) * i / RATE) * min(1, i / (0.2 * RATE)) * math.exp(-i / (0.5 * RATE)) for i in range(m)]
    mix(x, wh, 0.05, 0.05)
    hiss = lowpass(highpass(noise(m), 3000), 9000)
    hiss = [a * math.exp(-i / (0.25 * RATE)) for i, a in enumerate(hiss)]
    mix(x, hiss, 0.03, 0.12)
    return x


def beep(f, dur):
    n = int(dur * RATE)
    a = int(0.008 * RATE)
    return [math.sin(TAU * f * i / RATE) * min(1, i / a, (n - i) / a) * (0.7 + 0.3 * math.sin(TAU * f * 2 * i / RATE)) for i in range(n)]


def estop():
    n = int(2.2 * RATE)
    x = [0.0] * n
    # heavy plastic mushroom button: low clunk + click
    cl = [math.sin(TAU * (140 - 60 * i / 6000) * i / RATE) * math.exp(-i / (0.035 * RATE)) for i in range(int(0.2 * RATE))]
    mix(x, cl, 0.0, 1.0)
    mix(x, [s * 0.6 for s in highpass(noise(int(0.012 * RATE)), 1500)], 0.0, 1.0)
    # relay drops out
    mix(x, [s for s in highpass(noise(int(0.006 * RATE)), 3000)], 0.09, 0.6)
    # two-tone alarm beep (stop engaged)
    for k in range(3):
        mix(x, beep(988, 0.12), 0.2 + k * 0.26, 0.45)
        mix(x, beep(740, 0.12), 0.33 + k * 0.26, 0.45)
    # reset: button twisted back out, relay in, rising "ready" chime
    mix(x, [s * 0.5 for s in highpass(noise(int(0.01 * RATE)), 1500)], 1.15, 1.0)
    mix(x, [s for s in highpass(noise(int(0.006 * RATE)), 3000)], 1.25, 0.6)
    mix(x, beep(659, 0.14), 1.35, 0.35)
    mix(x, beep(988, 0.3), 1.5, 0.35)
    return x


paths = {
    "SW_CS07_StageHum": write("SW_CS07_StageHum", hum(8.0), 0.6),
    "SW_CS07_Step": write("SW_CS07_Step", step(), 0.7),
    "SW_CS07_SticksDown": write("SW_CS07_SticksDown", sticks_down(), 0.7),
    "SW_CS07_MonitorOn": write("SW_CS07_MonitorOn", monitor_on(), 0.6),
    "SW_CS07_EStopTest": write("SW_CS07_EStopTest", estop(), 0.7),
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
hum_asset = unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_CS07_StageHum")
hum_asset.set_editor_property("looping", True)
unreal.EditorAssetLibrary.save_loaded_asset(hum_asset)
for t in tasks:
    print("imported", list(t.get_editor_property("imported_object_paths")))
# [AI] 끝
