# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
# A/B scene captures with temporary light intensity multipliers (restored afterwards; nothing saved)
# CONFIGS: {name: {light_label_prefix: multiplier}}   SHOTS: {shot: (x,y,z,pitch,yaw)}
import unreal, json
CONFIGS = json.loads(r'''{"chk":{}}''')
SHOTS = json.loads(r'''{"eve":[8560,170,190,-5,90],"eveside":[8340,450,190,-5,0],"kane":[9945,-1450,200,-5,90]}''')
OUTDIR = r"C:\UE\BeatBreaker\Asset_Test\Saved\Captures\light"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = eas.get_all_level_actors()
lights = [(a.get_actor_label(), a.get_component_by_class(unreal.LightComponent)) for a in acts]
lights = [(l, c) for l, c in lights if c]
orig = {l: c.get_editor_property("intensity") for l, c in lights}
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
cc = cap.get_component_by_class(unreal.SceneCaptureComponent2D)
cc.set_editor_property("texture_target", rt)
cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
cc.set_editor_property("capture_every_frame", False)
cc.set_editor_property("fov_angle", 80.0)
HIDE = ["Gate_SpineAux", "Gate_KaneSpine", "Gate_KaneStairs", "StageScreen_Cover"]  # hidden in captures (gates open in play)
for a in acts:
    if any(a.get_actor_label().startswith(h) for h in HIDE):
        cc.hide_actor_components(a, True)
try:
    for cname, mults in CONFIGS.items():
        for l, c in lights:
            m = 1.0
            for pre, v in mults.items():
                if l.startswith(pre):
                    m = v
            c.set_intensity(orig[l] * m)
        for sname, (x, y, z, pitch, yaw) in SHOTS.items():
            cap.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, False)
            for _ in range(6):
                cc.capture_scene()
            unreal.RenderingLibrary.export_render_target(world, rt, OUTDIR, "%s_%s.png" % (cname, sname))
            print("saved", cname, sname)
finally:
    for l, c in lights:
        c.set_intensity(orig[l])
    eas.destroy_actor(cap)
    print("restored", len(lights), "lights")
# [AI] 끝
