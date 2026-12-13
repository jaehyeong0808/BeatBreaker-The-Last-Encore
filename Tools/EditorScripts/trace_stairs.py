# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
def profile(label, xs, y, ignore_labels=("Blocker_CRStairs",)):
    out = []
    for x in xs:
        hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, 1100), unreal.Vector(x, y, -50), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        z = None
        who = ""
        for h in hits:
            t = h.to_tuple()
            actor = t[9] if len(t) > 9 else None
            name = actor.get_actor_label() if actor else "?"
            if name in ignore_labels or name.startswith("CR_Sign") or "Pillar" in name:
                continue
            z = t[4].z if hasattr(t[4], "z") else None
            who = name
            break
        out.append("%d:%s(%s)" % (x, "%.0f" % z if z is not None else "-", who[:14]))
    print(label)
    for i in range(0, len(out), 6):
        print("   " + "  ".join(out[i:i + 6]))
profile("E stairs centerline y=500", range(9900, 10800, 50), 450)
profile("Stage stairs centerline y=0", range(8100, 8450, 25), 0)
# [AI] 끝
