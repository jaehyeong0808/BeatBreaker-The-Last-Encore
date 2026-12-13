# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "StageStairs":
        a.set_actor_location_and_rotation(unreal.Vector(8145, 100, 0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0), False, False)
        o, e = a.get_actor_bounds(False)
        print("stairs bounds x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
les.save_current_level()
# [AI] 끝
