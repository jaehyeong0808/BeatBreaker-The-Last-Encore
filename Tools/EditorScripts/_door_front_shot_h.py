# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Editor viewport: front view of the entrance door (from the plaza side) -> Saved\Shots\door_front_<TAG>.png
# HIDE_DOOR hides Entrance_Door in the editor for the shot (not saved).
TAG, HIDE_DOOR = "hidden", True
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "Entrance_Door":
        a.set_is_temporarily_hidden_in_editor(HIDE_DOOR)
ues.set_level_viewport_camera_info(unreal.Vector(4100, 0, 210), unreal.Rotator(0, 0, 0))
w = ues.get_editor_world()
unreal.SystemLibrary.execute_console_command(w, "HighResShot 1280x720 filename=C:/UE/BeatBreaker/Asset_Test/Saved/Shots/door_front_%s.png" % TAG)
print("shot", TAG)

# [AI] 끝
