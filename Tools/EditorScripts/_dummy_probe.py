# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def tr(s, e):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*s), unreal.Vector(*e), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    if not (t and t[0]): return None
    comp = t[10]
    face = t[15]
    mat = None
    try:
        r = comp.get_material_from_collision_face_index(face)
        mat = r
    except Exception as ex:
        mat = "ERR %s" % ex
    return ("%.0f,%.0f,%.0f" % (t[4].x, t[4].y, t[4].z), t[9].get_actor_label() if t[9] else None, face, mat)
# down at the dummy marker and around it
for dx in (-60, 0, 60):
    for dy in (-60, 0, 60):
        print((dx, dy), tr((11891 + dx, -2318 + dy, 520), (11891 + dx, -2318 + dy, 100)))
# [AI] 끝
