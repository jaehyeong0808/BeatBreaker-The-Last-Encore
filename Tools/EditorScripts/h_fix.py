# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(9900, -700, 250), unreal.Vector(10200, -700, 250), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
wx = hit[0].to_tuple()[4].x if isinstance(hit, tuple) and hit[1] else None
if wx is None:
    try:
        wx = hit.to_tuple()[4].x
    except Exception:
        wx = 10010.0
print("east wall face x", wx)
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if l == "H_BadgeReader_Text":
        a.set_actor_location_and_rotation(unreal.Vector(wx - 2, -700, 245), unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0), False, False)
    elif l == "H_PowerRestored_Text":
        a.set_actor_location_and_rotation(unreal.Vector(wx - 2, -700, 275), unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0), False, False)
    elif l == "H_BadgeReader_Glow":
        a.set_actor_location(unreal.Vector(wx - 30, -700, 255), False, False)
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
# [AI] 끝
