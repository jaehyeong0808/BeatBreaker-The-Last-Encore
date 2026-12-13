# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# 12-04: entrance plaza exposure fixed at EV 0 (same as lobby / hall)
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for v in eas.get_all_level_actors():
    if isinstance(v, unreal.PostProcessVolume) and v.get_actor_label() == "PP_Night":
        v.modify()
        s = v.get_editor_property("settings")
        s.set_editor_property("override_auto_exposure_min_brightness", True); s.set_editor_property("auto_exposure_min_brightness", 0.0)
        s.set_editor_property("override_auto_exposure_max_brightness", True); s.set_editor_property("auto_exposure_max_brightness", 0.0)
        v.set_editor_property("settings", s)
        s = v.get_editor_property("settings")
        print("PP_Night ev", s.get_editor_property("auto_exposure_min_brightness"), s.get_editor_property("auto_exposure_max_brightness"))
print("saved:", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_all_dirty_levels())
# [AI] 끝
