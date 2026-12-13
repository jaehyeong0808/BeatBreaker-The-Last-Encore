# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, wave, struct, math, random, os
# Fight / radio / monitor / flashback sounds, synthesised here (no outside assets) -> /Game/BeatBreaker/Audio/Sfx  (2026-12-04)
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
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * gain)) * 32767)) for s in samples))
    w.close()
    return path


class BP:
    """Simple state-variable band-pass / low-pass."""
    def __init__(self, f, q=0.7):
        self.set(f, q); self.lp = 0.0; self.bp = 0.0
    def set(self, f, q=0.7):
        self.f = 2 * math.sin(math.pi * min(f, RATE / 6) / RATE); self.q = 1.0 / q
    def run(self, x):
        self.lp += self.f * self.bp
        hp = x - self.lp - self.q * self.bp
        self.bp += self.f * hp
        return self.lp, self.bp, hp


def fade_edges(out, a=0.004, b=0.02):
    n = len(out); na = int(a * RATE); nb = int(b * RATE)
    for i in range(min(na, n)):
        out[i] *= i / na
    for i in range(min(nb, n)):
        out[n - 1 - i] *= i / nb
    return out


def radio_in():
    f = BP(1800, 1.2); out = []
    for i in range(int(0.22 * RATE)):
        t = i / RATE
        click = (1.0 if i < 30 else 0.0) * random.uniform(0.5, 1)
        _, bp, _ = f.run(random.uniform(-1, 1))
        burst = bp * (math.exp(-t / 0.05) * 1.2 + 0.25 * (t < 0.16))
        beep = math.sin(TAU * 1250 * t) * 0.35 * (0.02 < t < 0.09)
        out.append(click + burst + beep)
    return fade_edges(out)


def radio_out():
    f = BP(2200, 1.0); out = []
    for i in range(int(0.32 * RATE)):
        t = i / RATE
        _, bp, _ = f.run(random.uniform(-1, 1))
        out.append(bp * (0.9 * math.exp(-t / 0.12)) + (0.8 if 0.27 * RATE < i < 0.27 * RATE + 25 else 0))
    return fade_edges(out)


def radio_static():
    f = BP(2600, 0.8); f2 = BP(900, 0.5); out = []
    n = int(2.0 * RATE)
    for i in range(n):
        x = random.uniform(-1, 1)
        _, bp, _ = f.run(x)
        lp, _, _ = f2.run(x)
        crackle = random.uniform(-1, 1) * 3 if random.random() < 0.0009 else 0.0
        hum = math.sin(TAU * 120 * i / RATE) * 0.05
        out.append(bp * 0.6 + lp * 0.2 + crackle + hum)
    # seamless loop: crossfade the ends
    m = int(0.05 * RATE)
    for i in range(m):
        a = i / m
        out[i] = out[i] * a + out[n - m + i] * (1 - a)
    return out[: n - m]


def stick_click():
    out = []
    for i in range(int(0.09 * RATE)):
        t = i / RATE
        out.append((math.sin(TAU * 2350 * t) * 0.6 + math.sin(TAU * 3900 * t) * 0.3 + random.uniform(-1, 1) * 0.5 * math.exp(-t / 0.003)) * math.exp(-t / 0.018))
    return fade_edges(out, 0.0005)


def telegraph():
    out = []
    for i in range(int(0.45 * RATE)):
        t = i / RATE
        tom = math.sin(TAU * (95 + 70 * math.exp(-t / 0.04)) * t) * math.exp(-t / 0.18)
        metal = (math.sin(TAU * 740 * t) * 0.3 + math.sin(TAU * 1110 * t) * 0.2) * math.exp(-t / 0.09)
        out.append(tom + metal)
    return fade_edges(out, 0.001)


def shockwave():
    f = BP(300, 0.6); out = []
    for i in range(int(1.1 * RATE)):
        t = i / RATE
        f.set(1800 * math.exp(-t / 0.25) + 120, 0.6)
        _, bp, _ = f.run(random.uniform(-1, 1))
        boom = math.sin(TAU * (45 + 80 * math.exp(-t / 0.05)) * t) * math.exp(-t / 0.35)
        out.append(boom * 1.2 + bp * math.exp(-t / 0.4) * 0.9)
    return fade_edges(out, 0.001)


def player_hurt():
    out = []
    for i in range(int(0.35 * RATE)):
        t = i / RATE
        thud = math.sin(TAU * (70 + 120 * math.exp(-t / 0.02)) * t) * math.exp(-t / 0.12)
        crunch = random.uniform(-1, 1) * math.exp(-t / 0.035) * 0.7
        out.append(thud + crunch)
    return fade_edges(out, 0.0008)


def dodge():
    f = BP(400, 1.5); out = []
    n = int(0.32 * RATE)
    for i in range(n):
        t = i / RATE
        f.set(400 + 3200 * math.sin(math.pi * t / 0.32), 1.5)
        _, bp, _ = f.run(random.uniform(-1, 1))
        out.append(bp * math.sin(math.pi * t / 0.32))
    return fade_edges(out)


def crash():
    f = BP(6000, 0.4); out = []
    for i in range(int(1.4 * RATE)):
        t = i / RATE
        _, _, hp = f.run(random.uniform(-1, 1))
        kick = math.sin(TAU * (50 + 110 * math.exp(-t / 0.03)) * t) * math.exp(-t / 0.2)
        out.append(hp * math.exp(-t / 0.45) * 0.8 + kick)
    return fade_edges(out, 0.0008)


def perfect():
    out = []
    for i in range(int(0.4 * RATE)):
        t = i / RATE
        s = sum(math.sin(TAU * f * t) * a for f, a in ((1568, 0.5), (2349, 0.35), (3136, 0.25), (4699, 0.12)))
        out.append(s * math.exp(-t / 0.11))
    return fade_edges(out, 0.001)


def live_connect():
    out = []; f = BP(3000, 0.7)
    for i in range(int(1.3 * RATE)):
        t = i / RATE
        _, bp, _ = f.run(random.uniform(-1, 1))
        st = bp * (0.6 if t < 0.8 else 0.6 * math.exp(-(t - 0.8) / 0.08))
        chirp = 0.0
        for k, t0 in enumerate((0.15, 0.32, 0.49, 0.9)):
            tt = t - t0
            if 0 < tt < 0.07:
                chirp += math.sin(TAU * (900 + 500 * k) * tt) * 0.5
        lock = math.sin(TAU * 1760 * (t - 0.9)) * 0.4 * math.exp(-(t - 0.9) / 0.15) if t > 0.9 else 0.0
        out.append(st + chirp + lock)
    return fade_edges(out)


def monitor_static():
    out = []; n = int(1.5 * RATE)
    for i in range(n):
        x = random.uniform(-1, 1)
        out.append(x * 0.5 + math.sin(TAU * 15734 * i / RATE) * 0.04 + math.sin(TAU * 60 * i / RATE) * 0.08)
    m = int(0.03 * RATE)
    for i in range(m):
        a = i / m
        out[i] = out[i] * a + out[n - m + i] * (1 - a)
    return out[: n - m]


def flashback():
    out = []; f = BP(500, 0.6)
    n = int(1.8 * RATE)
    for i in range(n):
        t = i / RATE
        swell = min(1.0, t / 1.1) ** 2
        f.set(300 + 5000 * swell, 0.6)
        _, bp, _ = f.run(random.uniform(-1, 1))
        tt = t - 1.1
        bell = sum(math.sin(TAU * fr * tt) * a for fr, a in ((523, 0.6), (784, 0.4), (1046, 0.25))) * math.exp(-tt / 0.5) if tt > 0 else 0.0
        out.append(bp * swell * (1.0 if t < 1.1 else math.exp(-tt / 0.08)) + bell)
    return fade_edges(out)


def teleport():
    out = []
    for i in range(int(0.35 * RATE)):
        t = i / RATE
        f = 2400 * math.exp(-t / 0.08) + 200
        out.append(math.sin(TAU * f * t) * math.exp(-t / 0.12) + random.uniform(-1, 1) * 0.2 * math.exp(-t / 0.05))
    return fade_edges(out, 0.001)


def encore():
    out = []; f = BP(300, 1.2)
    n = int(0.8 * RATE)
    for i in range(n):
        t = i / RATE
        f.set(300 + 4000 * (t / 0.8) ** 2, 1.2)
        _, bp, _ = f.run(random.uniform(-1, 1))
        tone = math.sin(TAU * (220 + 660 * t / 0.8) * t) * 0.4
        out.append((bp + tone) * (t / 0.8))
    return fade_edges(out)


def drum_kick():
    # Punchy electronic kick (2026-12-05, Kane's drum layer over the fight music): pitch drop + click.
    out = []
    ph = 0.0
    for i in range(int(0.32 * RATE)):
        t = i / RATE
        f = 48 + 140 * math.exp(-t / 0.028)
        ph += TAU * f / RATE
        body = math.sin(ph) * math.exp(-t / 0.16)
        click = random.uniform(-1, 1) * math.exp(-t / 0.002) * 0.6
        out.append(math.tanh((body + click) * 1.6))
    return fade_edges(out, 0.0003)


def drum_snare():
    f = BP(1900, 0.8); out = []
    for i in range(int(0.25 * RATE)):
        t = i / RATE
        _, bp, hp = f.run(random.uniform(-1, 1))
        tone = math.sin(TAU * (190 + 60 * math.exp(-t / 0.01)) * t) * math.exp(-t / 0.05) * 0.7
        out.append(tone + (bp * 0.8 + hp * 0.35) * math.exp(-t / 0.075))
    return fade_edges(out, 0.0004)


def drum_hat():
    f = BP(8000, 0.5); out = []
    for i in range(int(0.07 * RATE)):
        t = i / RATE
        _, _, hp = f.run(random.uniform(-1, 1))
        out.append(hp * math.exp(-t / 0.018))
    return fade_edges(out, 0.0003)


ONLY = globals().get("BB_SFX_ONLY")   # set by a caller to (re)make only some sounds

SOUNDS = {
    "SW_BB_DrumKick": (drum_kick, 0.9, False), "SW_BB_DrumSnare": (drum_snare, 0.75, False), "SW_BB_DrumHat": (drum_hat, 0.5, False),
    "SW_BB_RadioIn": (radio_in, 0.6, False), "SW_BB_RadioOut": (radio_out, 0.55, False), "SW_BB_RadioStatic": (radio_static, 0.5, True),
    "SW_BB_StickClick": (stick_click, 0.8, False), "SW_BB_Telegraph": (telegraph, 0.75, False), "SW_BB_Shockwave": (shockwave, 0.85, False),
    "SW_BB_PlayerHurt": (player_hurt, 0.8, False), "SW_BB_Dodge": (dodge, 0.55, False), "SW_BB_Break": (crash, 0.85, False),
    "SW_BB_Perfect": (perfect, 0.5, False), "SW_BB_LiveConnect": (live_connect, 0.6, False), "SW_BB_MonitorStatic": (monitor_static, 0.35, True),
    "SW_BB_Flashback": (flashback, 0.6, False), "SW_BB_Teleport": (teleport, 0.6, False), "SW_BB_Encore": (encore, 0.6, False),
}
if ONLY:
    SOUNDS = {k: v for k, v in SOUNDS.items() if k in ONLY}
tasks = []
for name, (fn, level, loop) in SOUNDS.items():
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", write(name, fn(), level))
    t.set_editor_property("destination_path", "/Game/BeatBreaker/Audio/Sfx")
    t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for name, (fn, level, loop) in SOUNDS.items():
    p = "/Game/BeatBreaker/Audio/Sfx/" + name
    sw = unreal.load_asset(p)
    sw.set_editor_property("looping", loop)
    unreal.EditorAssetLibrary.save_asset(p)
    print("sfx", name, "%.2fs" % sw.get_editor_property("duration"), "loop" if loop else "")
# [AI] 끝
