# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
for how in ("ctor", "kw", "import"):
    try:
        if how == "ctor": t = unreal.TriangleID(5)
        elif how == "kw": t = unreal.TriangleID(id_value=5)
        else:
            t = unreal.TriangleID(); t.import_text("(IDValue=5)")
        print(how, t.id_value)
    except Exception as e:
        print(how, "ERR", e)
# [AI] 끝
