# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE anim viewer: plays ANIM on Leon (single node) at RATE, turns him side-on to the camera so the floor contact
# and the motion can be checked with winshot.ps1. ANIM = "" -> back to the anim blueprint.
ANIM = "__ANIM__"
RATE = float("__RATE__")
YAW = float("__YAW__")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
if ANIM:
    a = unreal.load_asset(ANIM)
    cr = pc.get_control_rotation()
    pawn.set_actor_rotation(unreal.Rotator(0, cr.yaw + YAW, 0), False)
    mesh.play_animation(a, True)
    mesh.set_play_rate(RATE)
    mesh.set_position(0.0, False)
    print("playing", a.get_name(), "len %.3f" % a.get_play_length(), "rate", RATE)
else:
    mesh.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
    print("anim bp")
loc = pawn.get_actor_location()
cap = pawn.get_component_by_class(unreal.CapsuleComponent)
print("actor z %.1f capsule half %.1f -> floor %.1f" % (loc.z, cap.get_scaled_capsule_half_height(), loc.z - cap.get_scaled_capsule_half_height()))
print("mesh rel", mesh.get_editor_property("relative_location"))
# [AI] 끝
