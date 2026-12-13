# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Blender (headless) MP3 -> WAV converter. UE cannot import MP3 directly.
# blender.exe -b --factory-startup --python mp3_to_wav.py -- <in.mp3> <out.wav>
import aud, sys

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
snd = aud.Sound(src).resample(44100, False)
snd.write(dst, rate=44100, channels=aud.CHANNELS_STEREO, format=aud.FORMAT_S16,
          container=aud.CONTAINER_WAV, codec=aud.CODEC_PCM)
print("WROTE", dst, "seconds", snd.length / 44100.0)
# [AI] 끝
