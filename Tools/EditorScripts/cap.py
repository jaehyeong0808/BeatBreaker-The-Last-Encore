import unreal, os
SHOTS = __SHOTS__
OUTDIR = r"__OUTDIR__"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
cc = cap.get_component_by_class(unreal.SceneCaptureComponent2D)
cc.set_editor_property("texture_target", rt)
cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
cc.set_editor_property("capture_every_frame", False)
cc.set_editor_property("fov_angle", 80.0)
for name, (x, y, z, pitch, yaw) in SHOTS.items():
    cap.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, False)
    for _ in range(3):
        cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, OUTDIR, name + ".png")
    print("saved", name)
eas.destroy_actor(cap)
