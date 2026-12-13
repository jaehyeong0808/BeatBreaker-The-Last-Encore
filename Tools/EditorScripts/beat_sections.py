# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Blender headless: beat clarity per frequency band, fixed BPM, loud sections only.
# "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup --python Tools\ZoneA\beat_sections.py -- a.wav 136 b.wav 128 ...
# Why: a deep sub kick (35-110 Hz) can be perfectly regular and still be inaudible on laptop speakers / under loud
# off-beat synths. So clarity (onset on the beat / onset in the middle of the beat) is measured per band:
#   SUB 35-110 Hz (sub kick) / PUNCH 110-300 Hz (kick body) / MID 300-4000 Hz (synths, claps) /
#   SMALL = everything above 150 Hz (what small speakers play) / FULL 30-12000 Hz.
# OFFB = onset on the off-beat (half beat) / onset on the beat in FULL: > 1 means the off-beat is the louder accent.
# Only the loud 8-bar blocks (>= 70% of the loudest block) are used, so intros and breakdowns don't pull values down.
# With "blocks" as the last argument it also prints every 8-bar block (loudness + FULL / SMALL clarity).
import sys, wave
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
show_blocks = bool(args) and args[-1] == "blocks"
if show_blocks:
    args = args[:-1]
BANDS = (("SUB", 35, 110), ("PUNCH", 110, 300), ("MID", 300, 4000), ("SMALL", 150, 12000), ("FULL", 30, 12000))
for path, bpm in zip(args[0::2], args[1::2]):
    bpm = float(bpm)
    w = wave.open(path, "rb")
    sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32).reshape(-1, ch).mean(axis=1)
    w.close()
    hop, win = 512, 2048
    frames = (len(a) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(frames)[:, None]
    spec = np.abs(np.fft.rfft(a[idx] * np.hanning(win)[None, :], axis=1))
    freqs = np.fft.rfftfreq(win, 1.0 / sr)
    fps = sr / hop
    t = np.arange(frames) / fps
    p = 60.0 / bpm

    def onset(lo, hi):
        b = np.log1p(spec[:, (freqs >= lo) & (freqs < hi)].sum(axis=1))
        return np.maximum(np.diff(b, prepend=b[0]), 0.0)

    on = {name: onset(lo, hi) for name, lo, hi in BANDS}
    # beat phase from the FULL band (what the ear follows), refined on a 96-step grid
    best, bp = -1.0, 0.0
    for ph0 in np.linspace(0, p, 96, endpoint=False):
        ph = ((t - ph0) / p) % 1.0
        v = on["FULL"][(ph < 0.05) | (ph > 0.95)].mean()
        if v > best:
            best, bp = v, ph0
    ph = ((t - bp) / p) % 1.0
    m_on = (ph < 0.06) | (ph > 0.94)
    m_mid = ((ph > 0.2) & (ph < 0.4)) | ((ph > 0.6) & (ph < 0.8))   # between beat and off-beat
    m_half = (ph > 0.44) & (ph < 0.56)
    loud = np.sqrt((spec ** 2).sum(axis=1))
    blk = 32 * p
    starts = np.arange(bp, t[-1] - blk, blk)
    bl = np.array([loud[(t >= s) & (t < s + blk)].mean() for s in starts])
    keep = np.zeros(frames, bool)
    for s, l in zip(starts, bl):
        if l >= 0.7 * bl.max():
            keep |= (t >= s) & (t < s + blk)

    def clar(e, m=keep):
        return e[m & m_on].mean() / (e[m & m_mid].mean() + 1e-9)

    # Busy-ness: onset peaks per beat in the SMALL band (local maxima above 1.5x the loud-section median), and
    # brightness: spectral centroid in Hz over the loud blocks. A ratio alone rewards empty space between beats;
    # these two say how much is happening and how bright it sounds.
    e = on["SMALL"]
    thr = 1.5 * np.median(e[keep]) + 1e-9
    pk = (e[1:-1] > e[:-2]) & (e[1:-1] >= e[2:]) & (e[1:-1] > thr) & keep[1:-1]
    dens = pk.sum() / (keep.sum() / fps / p)
    cen = float((spec[keep] * freqs[None, :]).sum() / (spec[keep].sum() + 1e-9))
    vals = "  ".join("%s %.2f" % (name, clar(on[name])) for name, _, _ in BANDS) + " | DENS %.2f/beat  BRIGHT %.0fHz" % (dens, cen)
    offb = on["FULL"][keep & m_half].mean() / (on["FULL"][keep & m_on].mean() + 1e-9)
    print("CLR %-22s bpm %.1f phase %.3fs | %s | OFFB %.2f | loud blocks %d/%d (%.0f%%) | len %.1fs" % (
        path.split("\\")[-1], bpm, bp, vals, offb, int((bl >= 0.7 * bl.max()).sum()), len(bl),
        100.0 * (bl >= 0.7 * bl.max()).mean(), len(a) / sr))
    if show_blocks:
        for s, l in zip(starts, bl):
            m = (t >= s) & (t < s + blk)
            print("BLK %-12s %6.1f-%6.1fs bars %3d-%3d  loud %.2f  full %.2f  small %.2f" % (
                path.split("\\")[-1][:12], s, s + blk, round((s - bp) / (4 * p)), round((s - bp) / (4 * p)) + 7,
                l / bl.max(), clar(on["FULL"], m), clar(on["SMALL"], m)))
# [AI] 끝
