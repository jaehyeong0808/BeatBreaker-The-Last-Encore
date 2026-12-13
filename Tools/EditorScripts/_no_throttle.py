# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Keep the editor running at full speed while minimised (tests through remote Python).
cls = unreal.load_class(None, "/Script/UnrealEd.EditorPerformanceSettings")
s = unreal.get_default_object(cls)
for n in ("throttle_cpu_when_not_foreground", "b_throttle_cpu_when_not_foreground", "ThrottleCPUWhenNotForeground", "bThrottleCPUWhenNotForeground"):
    try:
        s.set_editor_property(n, False)
        print("THROTTLE off via", n)
        break
    except Exception as e:
        pass
else:
    print("THROTTLE names:", [d for d in dir(s) if "hrottl" in d.lower()])
# [AI] 끝
