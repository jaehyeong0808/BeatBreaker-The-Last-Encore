# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Measures the opening of Entrance_Wall around the entrance door (line traces that ignore the door).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
door = None
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "Entrance_Door":
        door = a
X = 4641.0
def tr(s, e):
    h = unreal.SystemLibrary.line_trace_single(w, s, e, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [door], unreal.DrawDebugTrace.NONE, True)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[4], (t[9].get_actor_label() if t[9] else None)
for z in (60, 150, 250):
    print("z", z, "+Y", tr(unreal.Vector(X, 0, z), unreal.Vector(X, 600, z)), "-Y", tr(unreal.Vector(X, 0, z), unreal.Vector(X, -600, z)))
for y in (-150, 0, 150):
    print("y", y, "up", tr(unreal.Vector(X, y, 20), unreal.Vector(X, y, 800)))
for x in (4560, 4600, 4700, 4740):
    print("x", x, "+Y", tr(unreal.Vector(x, 0, 150), unreal.Vector(x, 600, 150)))
# [AI] 끝
