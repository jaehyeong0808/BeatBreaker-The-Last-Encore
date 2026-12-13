# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
def tr(a, b):
    h = unreal.SystemLibrary.line_trace_single(w, a, b, TQ, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return (t[4], t[9].get_actor_label() if t[9] else "?") if t and t[0] else (None, None)
print("Back wall / screen: hit x per (y, z) tracing +X from x=8300")
print("   z\\y " + " ".join("%5d" % y for y in range(-1000, 1001, 100)))
for z in range(900, 99, -50):
    row = []
    for y in range(-1000, 1001, 100):
        p, lab = tr(unreal.Vector(8300, y, z), unreal.Vector(9300, y, z))
        row.append("%5s" % ("-" if p is None else "%d" % (p.x - 8000)))
    print("%5d  " % z + " ".join(row))
p, lab = tr(unreal.Vector(8300, 0, 500), unreal.Vector(9300, 0, 500))
print("screen actor:", lab, p)
print("Stage floor objects: top z per cell (x rows, y cols), stage floor ~90")
print("   x\\y " + " ".join("%4d" % y for y in range(-1000, 1001, 100)))
for x in range(9000, 8100, -60):
    row = []
    for y in range(-1000, 1001, 100):
        p, lab = tr(unreal.Vector(x, y, 600), unreal.Vector(x, y, 0))
        row.append("%4s" % ("-" if p is None else "%d" % p.z))
    print("%5d  " % x + " ".join(row))
for lab in ("MK_KaneSpawn", "MK_EveSpawn", "MK_BB_EvePosition", "MK_BB_LastEncoreStart"):
    pass
# [AI] 끝
