# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Opening cutscene preview during PIE (after title skip): pose the player with an anim at a time, optional phone, camera.
# __ANIM__ = asset path or "abp" (back to anim blueprint); __TIME__ seconds; __CAM__ "x,y,z,pitch,yaw,fov" or "";
# __PHONE__ = "x,y,z,roll,pitch,yaw" relative to the LeftHand bone, or "" (none) ; __SOCKET__ bone name
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
mesh = pawn.get_editor_property("mesh")
ANIM, TIME, CAM, PHONE, SOCKET = "__ANIM__", float("__TIME__"), "__CAM__", "__PHONE__", "__SOCKET__"
if ANIM == "abp":
    mesh.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
else:
    a = unreal.load_asset(ANIM)
    mesh.play_animation(a, False)
    mesh.set_position(TIME, False)
    mesh.set_play_rate(0.0)
phs = unreal.GameplayStatics.get_all_actors_with_tag(w, "TMPPhone")
if phs:
    ph = phs[0]
    if PHONE:
        v = [float(x) for x in PHONE.split(",")]
        ph.attach_to_component(mesh, SOCKET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
        ph.root_component.set_relative_location_and_rotation(unreal.Vector(v[0], v[1], v[2]), unreal.Rotator(roll=v[3], pitch=v[4], yaw=v[5]), False, True)
        ph.set_actor_hidden_in_game(False)
    else:
        ph.set_actor_hidden_in_game(True)
if CAM:
    v = [float(x) for x in CAM.split(",")]
    cam = pawn.get_component_by_class(unreal.CameraComponent)
    cam.detach_from_component(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD)
    cam.set_world_location_and_rotation(unreal.Vector(v[0], v[1], v[2]), unreal.Rotator(roll=0.0, pitch=v[3], yaw=v[4]), False, True)
    cam.set_editor_property("field_of_view", v[5] if len(v) > 5 else 40.0)
print("preview", ANIM, TIME, CAM, PHONE)
# [AI] 끝
