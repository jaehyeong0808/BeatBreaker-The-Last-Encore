# (2026-12-12) Area background music: MP3 -> seamless looping WAV (Blender headless, aud + numpy).
# "Unwritten Return" / "Spellbound" / "Lightless Dawn" / "Dreams Become Real" - Kevin MacLeod (incompetech.com), CC BY 4.0.
# Edits (credited as "편집하여 사용함"): leading / trailing silence cut, the last CF seconds cross-faded into the start so
# the file loops without a gap or a jump (equal-power), level normalised to the same loudness (RMS).
# "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup --python Tools\ZoneA\music_area_make.py -- <mp3 dir> <out dir>
import aud, sys, os
import numpy as np

src_dir, out_dir = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(out_dir, exist_ok=True)
RATE = 44100
CF = 4.0
TARGET_RMS = 0.11
for title, name in (("Unwritten Return", "Area_UnwrittenReturn"), ("Spellbound", "Area_Spellbound"),
                    ("Lightless Dawn", "Area_LightlessDawn"), ("Dreams Become Real", "Area_DreamsBecomeReal")):
    snd = aud.Sound(os.path.join(src_dir, title + ".mp3")).resample(RATE, False)
    x = np.array(snd.data(), dtype=np.float32)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    x = x[:, :2]
    env = np.abs(x).max(1)
    thr = 10 ** (-48 / 20.0)
    loud = np.where(env > thr)[0]
    a, b = int(loud[0]), int(loud[-1]) + 1
    x = x[a:b]
    n = len(x)
    cf = int(CF * RATE)
    t = np.linspace(0.0, 1.0, cf, dtype=np.float32)[:, None]
    w_in, w_out = np.sin(0.5 * np.pi * t), np.cos(0.5 * np.pi * t)
    y = x[: n - cf].copy()
    y[:cf] = x[:cf] * w_in + x[n - cf:] * w_out
    rms = float(np.sqrt(np.mean(y ** 2)))
    y *= TARGET_RMS / max(rms, 1e-6)
    peak = float(np.abs(y).max())
    if peak > 0.98:
        y *= 0.98 / peak
    out = os.path.join(out_dir, name + ".wav")
    aud.Sound.buffer(np.ascontiguousarray(y), RATE).write(out, rate=RATE, channels=aud.CHANNELS_STEREO, format=aud.FORMAT_S16,
                                                          container=aud.CONTAINER_WAV, codec=aud.CODEC_PCM)
    print("WROTE %s %.1f s (cut %.2f s head, %.2f s tail) rms %.3f -> %.3f peak %.2f" % (
        out, len(y) / RATE, a / RATE, (len(env) - b) / RATE, rms, TARGET_RMS, min(peak, 0.98)))
