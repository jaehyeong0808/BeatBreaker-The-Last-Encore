# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def grid(title, xs, ys, ztop):
    print(title, "(rows = y, cols = x; value = floor z, '.' = no floor)")
    print("        " + " ".join("%5d" % x for x in xs))
    for y in ys:
        row = []
        for x in xs:
            hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, ztop), unreal.Vector(x, y, -200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True) or []
            z = None
            for h in hits:
                t = h.to_tuple()
                z = t[4].z
                break
            row.append("%5s" % ("." if z is None else "%d" % z))
        print("%6d  " % y + " ".join(row))
grid("Behind archive (upper link)", list(range(9950, 10450, 50)), list(range(200, 1050, 75)), 330)
grid("Stage turn (lower)", list(range(8900, 9650, 50)), list(range(600, 1260, 60)), 250)
# [AI] 끝
