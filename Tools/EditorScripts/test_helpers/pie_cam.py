# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# PIE stills from camera actors (by label), using the live monitor's capture component
SHOTS = __SHOTS__
EV = __EV__
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
OUT = "C:/UE/BeatBreaker_1210_test/Asset_Test/Saved/TestShots"
acts = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)}
mon = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBLiveMonitor)][0]
cc = mon.get_component_by_class(unreal.SceneCaptureComponent2D)
keep = (cc.get_world_location(), cc.get_world_rotation(), cc.get_editor_property("texture_target"), cc.get_editor_property("fov_angle"),
        cc.get_editor_property("primitive_render_mode"), cc.get_editor_property("post_process_settings"), cc.get_editor_property("capture_source"))
pp = unreal.PostProcessSettings()
pp.set_editor_property("override_auto_exposure_method", True); pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property("override_auto_exposure_bias", True); pp.set_editor_property("auto_exposure_bias", EV)
cc.set_editor_property("post_process_settings", pp)
cc.set_editor_property("primitive_render_mode", unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
cc.set_editor_property("texture_target", rt)
cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
try:
    for name, lab in SHOTS:
        a = acts[lab]
        camc = a.get_component_by_class(unreal.CameraComponent)
        if camc:
            loc, rot, fov = camc.get_world_location(), camc.get_world_rotation(), camc.field_of_view
        else:
            sc2 = a.get_component_by_class(unreal.SceneCaptureComponent2D)
            loc, rot, fov = sc2.get_world_location(), sc2.get_world_rotation(), sc2.fov_angle
        cc.set_world_location_and_rotation(loc, rot, False, True)
        cc.set_editor_property("fov_angle", fov)
        cc.capture_scene()
        unreal.RenderingLibrary.export_render_target(w, rt, OUT, name + ".png")
finally:
    cc.set_world_location_and_rotation(keep[0], keep[1], False, True)
    cc.set_editor_property("texture_target", keep[2]); cc.set_editor_property("fov_angle", keep[3])
    cc.set_editor_property("primitive_render_mode", keep[4]); cc.set_editor_property("post_process_settings", keep[5]); cc.set_editor_property("capture_source", keep[6])
print("cam stills", [s[0] for s in SHOTS])
# [AI] 끝
