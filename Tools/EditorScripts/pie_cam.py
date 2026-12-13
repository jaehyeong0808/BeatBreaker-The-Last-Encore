# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# During PIE: "x,y,z,pitch,yaw[,fov]" -> detach the player's camera and place it freely; "off" -> reattach to the spring arm
import unreal
ARG = "__ARG__"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
cam = pawn.get_component_by_class(unreal.CameraComponent)
arm = pawn.get_component_by_class(unreal.SpringArmComponent)
if ARG == "off":
    cam.attach_to_component(arm, "SpringEndpoint", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
    cam.set_editor_property("field_of_view", 90.0)
    print("cam reattached")
else:
    v = [float(t) for t in ARG.split(",")]
    cam.detach_from_component(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD)
    cam.set_world_location_and_rotation(unreal.Vector(v[0], v[1], v[2]), unreal.Rotator(roll=0.0, pitch=v[3], yaw=v[4]), False, True)
    cam.set_editor_property("field_of_view", v[5] if len(v) > 5 else 85.0)
    print("cam at", ARG)
# [AI] 끝
