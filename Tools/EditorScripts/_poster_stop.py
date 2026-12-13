# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
st = builtins._bb_poster
try:
    unreal.unregister_slate_post_tick_callback(st["h"])
except Exception as e:
    print(e)
# [AI] 끝
