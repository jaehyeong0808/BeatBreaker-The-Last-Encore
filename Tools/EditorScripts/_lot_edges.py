# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def fz(x, y):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 600), unreal.Vector(x, y, -500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return (round(t[4].z), t[9].get_actor_label()) if t and t[0] else None
def edges(fixed, rng, axis):
    out, prev = [], "x"
    for v in rng:
        p = (v, fixed) if axis == "x" else (fixed, v)
        r = fz(*p)
        k = "none" if r is None else ("z%d %s" % r)
        if k != prev: out.append((v, k)); prev = k
    return out
for y in (2000, -2000):
    print("y", y, "along x:", edges(y, range(-700, 4760, 25), "x"))
for x in (0, 4000):
    print("x", x, "along y+:", edges(x, range(1000, 2700, 25), "y"))
    print("x", x, "along y-:", edges(x, range(-1000, -2700, -25), "y"))
# [AI] 끝
