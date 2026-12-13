# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
# Opening cutscene preview during PIE (after title skip): pose the player with an anim at a time, optional phone, camera.
# /Game/BeatBreaker/Cutscene/Opening/A_Rion_Opening = asset path or "abp" (back to anim blueprint); 25.85 seconds; 560,-120,150,-1,147,45 "x,y,z,pitch,yaw,fov" or "";
# 4.03,-0.92,-3.82,158.28,-41.45,-20.58 = "x,y,z,roll,pitch,yaw" relative to the LeftHand bone, or "" (none) ; LeftHand bone name
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
mesh = pawn.get_editor_property("mesh")
ANIM, TIME, CAM, PHONE, SOCKET = "/Game/BeatBreaker/Cutscene/Opening/A_Rion_Opening", float("25.85"), "560,-120,150,-1,147,45", "4.03,-0.92,-3.82,158.28,-41.45,-20.58", "LeftHand"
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
