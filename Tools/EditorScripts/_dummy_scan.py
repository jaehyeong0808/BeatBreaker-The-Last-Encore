# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
mel = unreal.MaterialEditingLibrary
def hit(s, e):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*s), unreal.Vector(*e), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    if not (t and t[0]) or not t[9] or t[9].get_actor_label() != "BB_02___Fittings_and_signage_001": return None
    m = t[10].get_material_from_collision_face_index(t[15])
    return t[4], (m[0].get_name() if m and m[0] else None), m[1] if m else None
mats = {}
xs, ys, zs = [], [], []
for x in range(11700, 12100, 20):
    for y in range(-2520, -2120, 20):
        r = hit((x, y, 540), (x, y, 118))
        if r and r[0].z > 125:
            mats[(r[1], r[2])] = mats.get((r[1], r[2]), 0) + 1
            xs.append(x); ys.append(y); zs.append(r[0].z)
print("top-down hits above floor:", len(xs))
if xs: print("x %d..%d y %d..%d top z %.0f" % (min(xs), max(xs), min(ys), max(ys), max(zs)))
print("materials", mats)
# side scans
side = {}
for z in range(130, 340, 20):
    for y in range(-2500, -2140, 20):
        r = hit((11650, y, z), (12100, y, z))
        if r and abs(r[0].x - 11891) < 200:
            side[(r[1], r[2])] = side.get((r[1], r[2]), 0) + 1
print("side materials", side)
for p in ("/Game/BeatBreaker/Materials/MI_BB_CRTBackground_Hole",):
    m = unreal.load_asset(p)
    print(p, "parent", m.get_editor_property("parent").get_path_name())
    print("  scalars", [str(x) for x in mel.get_scalar_parameter_names(m)])
    print("  vectors", [(str(x), mel.get_material_instance_vector_parameter_value(m, x)) for x in mel.get_vector_parameter_names(m)][:30])
# [AI] 끝
