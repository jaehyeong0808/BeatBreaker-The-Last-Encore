# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for v in eas.get_all_level_actors():
    if isinstance(v, unreal.PostProcessVolume):
        s = v.get_editor_property("settings")
        out = []
        for p in ["override_auto_exposure_method", "auto_exposure_method", "override_auto_exposure_min_brightness", "auto_exposure_min_brightness",
                  "override_auto_exposure_max_brightness", "auto_exposure_max_brightness", "override_auto_exposure_bias", "auto_exposure_bias",
                  "override_auto_exposure_apply_physical_camera_exposure", "auto_exposure_apply_physical_camera_exposure"]:
            out.append("%s=%s" % (p.replace("auto_exposure_", "ae_"), s.get_editor_property(p)))
        print(v.get_actor_label(), v.get_editor_property("unbound"), v.get_level().get_outer().get_name(), "\n   " + " ".join(out))
# [AI] 끝
