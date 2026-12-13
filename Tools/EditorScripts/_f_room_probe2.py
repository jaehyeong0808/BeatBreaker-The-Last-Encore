# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# L_E practice area: floor height and free distance in 12 directions from a few points (line traces).
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def tr(a, b):
    h = unreal.SystemLibrary.line_trace_single(w, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    if h is None:
        return None
    t = h.to_tuple()
    return (t[4], t[9].get_actor_label() if t[9] else "") if t[0] else None


for (x, y) in ((11780, -2100), (11650, -2000), (11900, -1950), (12050, -2100), (11600, -2250)):
    f = tr(unreal.Vector(x, y, 400), unreal.Vector(x, y, -200))
    fz = f[0].z if f else None
    out = []
    for k in range(12):
        a = math.radians(k * 30)
        s = unreal.Vector(x, y, (fz or 117) + 100)
        e = s + unreal.Vector(math.cos(a), math.sin(a), 0) * 1500
        h = tr(s, e)
        out.append("%3d:%4.0f" % (k * 30, (h[0] - s).length() if h else 1500))
    print("P(%d,%d) floor %s %s | %s" % (x, y, fz, f[1] if f else "", " ".join(out)))


# [AI] 끝
