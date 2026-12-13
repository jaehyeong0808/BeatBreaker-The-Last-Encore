# Blender (headless) MP3 -> WAV converter. UE cannot import MP3 directly.
# blender.exe -b --factory-startup --python mp3_to_wav.py -- <in.mp3> <out.wav>
import aud, sys

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
snd = aud.Sound(src).resample(44100, False)
snd.write(dst, rate=44100, channels=aud.CHANNELS_STEREO, format=aud.FORMAT_S16,
          container=aud.CONTAINER_WAV, codec=aud.CODEC_PCM)
print("WROTE", dst, "seconds", snd.length / 44100.0)
