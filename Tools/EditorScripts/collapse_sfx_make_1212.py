import unreal, math, random, struct, wave, os
# (2026-12-12) Synthesised sounds for the accident flashback (no outside files):
#   SW_FX_Crash      big truss crash: low boom + noise burst + inharmonic metal ring + debris rattle (2.2 s)
#   SW_FX_CrashSmall a light falling: shorter, higher (1.2 s)
#   SW_FX_Creak      steel groaning under load (1.6 s)
# WAVs in Tools/Sfx_wav/Collapse, imported to /Game/BeatBreaker/Story/Collapse1212. Re-runnable (replaces).
SR = 44100
OUT = "C:/UE/BeatBreaker_1210_test/Asset_Test/Tools/Sfx_wav/Collapse"
os.makedirs(OUT, exist_ok=True)
DIR = "/Game/BeatBreaker/Story/Collapse1212"


def write(name, x):
    peak = max(1e-6, max(abs(v) for v in x))
    g = 0.92 / peak
    with wave.open(OUT + "/" + name + ".wav", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v * g)) * 32767)) for v in x))


def crash(seed, length, boom_f, ring, rattle_n, bright):
    rnd = random.Random(seed)
    n = int(SR * length)
    x = [0.0] * n
    lp = 0.0
    a = 0.25 if bright else 0.12
    ph = 0.0
    for i in range(n):
        t = i / SR
        # low boom, pitch falling
        f = boom_f * (1.0 - 0.45 * min(t / 0.5, 1.0))
        ph += 2 * math.pi * f / SR
        v = math.sin(ph) * math.exp(-t * 7.0) * 1.0
        # noise burst (one-pole low-pass)
        lp += a * (rnd.uniform(-1, 1) - lp)
        v += lp * math.exp(-t * (9.0 if bright else 6.0)) * 1.6
        # metal ring
        for fr, dec, amp in ring:
            v += math.sin(2 * math.pi * fr * t + fr) * math.exp(-t * dec) * amp
        x[i] = v
    # debris rattle: short clicks getting sparser and quieter
    for k in range(rattle_n):
        t0 = 0.12 + (length - 0.4) * (k / rattle_n) ** 1.4 + rnd.uniform(-0.03, 0.03)
        amp = 0.5 * (1.0 - k / rattle_n) + 0.08
        fr = rnd.uniform(900, 2600)
        i0 = int(t0 * SR)
        for j in range(int(0.035 * SR)):
            if 0 <= i0 + j < n:
                tt = j / SR
                x[i0 + j] += math.sin(2 * math.pi * fr * tt) * math.exp(-tt * 140) * amp * rnd.uniform(0.6, 1.0)
    # fade the tail
    for i in range(n):
        t = i / SR
        if t > length - 0.3:
            x[i] *= max(0.0, (length - t) / 0.3)
    return x


write("SW_FX_Crash", crash(3, 2.2, 62.0, [(287, 2.2, 0.22), (471, 3.0, 0.18), (733, 3.6, 0.15), (1149, 4.5, 0.12), (1810, 6.0, 0.08), (2630, 7.5, 0.05)], 26, False))
write("SW_FX_CrashSmall", crash(11, 1.2, 110.0, [(612, 5.0, 0.2), (958, 6.0, 0.16), (1544, 7.5, 0.1), (2391, 9.0, 0.06)], 10, True))

# creak: buzzy tone sliding down with a slow wobble, through a resonance
n = int(SR * 1.6)
rnd = random.Random(5)
x = []
ph = 0.0
y1 = y2 = 0.0
r, fc = 0.985, 420.0
c1, c2 = 2 * r * math.cos(2 * math.pi * fc / SR), -r * r
for i in range(n):
    t = i / SR
    f = 78 - 22 * (t / 1.6) + 6 * math.sin(2 * math.pi * 2.3 * t) + rnd.uniform(-2, 2)
    ph += f / SR
    saw = 2 * (ph - math.floor(ph)) - 1
    env = min(1.0, t / 0.25) * min(1.0, (1.6 - t) / 0.4) * (0.75 + 0.25 * math.sin(2 * math.pi * 5.1 * t))
    y = saw * env * 0.2 + c1 * y1 + c2 * y2
    y2, y1 = y1, y
    x.append(y + saw * env * 0.15)
write("SW_FX_Creak", x)

at = unreal.AssetToolsHelpers.get_asset_tools()
tasks = []
for name in ("SW_FX_Crash", "SW_FX_CrashSmall", "SW_FX_Creak"):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", OUT + "/" + name + ".wav")
    t.set_editor_property("destination_path", DIR)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
at.import_asset_tasks(tasks)
for name in ("SW_FX_Crash", "SW_FX_CrashSmall", "SW_FX_Creak"):
    a = unreal.load_asset(DIR + "/" + name)
    print(name, "%.2fs" % a.get_editor_property("duration") if a else None)
