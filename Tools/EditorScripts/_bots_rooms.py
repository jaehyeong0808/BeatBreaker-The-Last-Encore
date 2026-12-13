# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if any(k in l.lower() for k in ("robot", "dummy", "bot", "manny", "practice", "training")):
        o, e = a.get_actor_bounds(False)
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        skc = a.get_component_by_class(unreal.SkeletalMeshComponent)
        m = (smc.static_mesh.get_name() if smc and smc.static_mesh else "") + (skc.get_skinned_asset().get_name() if skc and skc.get_skinned_asset() else "")
        print("%-34s %-20s %-14s o(%.0f,%.0f,%.0f) e(%.0f,%.0f,%.0f) %s hidden=%s" % (l, a.get_class().get_name()[:20], a.get_outer().get_outer().get_name(), o.x, o.y, o.z, e.x, e.y, e.z, m, a.get_editor_property("hidden")))
# training room size: walls via traces from the robot fight point
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def tr(s, e):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*s), unreal.Vector(*e), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return round((t[4] - unreal.Vector(*s)).length()) if t and t[0] else None
for name, p in (("TrainingRoom TP_RobotFight", (11930, -2046, 200)), ("KaneFight", (12935, -1820, 200)), ("Lobby centre", (5500, 0, 150)), ("Lobby2", (6500, 0, 150))):
    print(name, "+X", tr(p, (p[0]+3000, p[1], p[2])), "-X", tr(p, (p[0]-3000, p[1], p[2])), "+Y", tr(p, (p[0], p[1]+3000, p[2])), "-Y", tr(p, (p[0], p[1]-3000, p[2])))
# [AI] 끝
