# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
for c in [unreal.IKRigController, unreal.IKRetargeterController, unreal.IKRetargetBatchOperation]:
    print("==", c.__name__)
    for n in dir(c):
        if not n.startswith("_") and n not in dir(unreal.Object):
            try:
                doc = getattr(c, n).__doc__ or ""
            except Exception:
                doc = ""
            print("  ", n, "::", doc.strip().split("\n")[0][:170])
# [AI] 끝
