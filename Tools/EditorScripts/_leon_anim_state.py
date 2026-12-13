# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# PIE: Leon's animation mode / asset / arm angle (T-pose = upper arm horizontal).
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
m = pawn.mesh
inst = m.get_anim_instance()
asset = None
if isinstance(inst, unreal.AnimSingleNodeInstance):
    try:
        asset = inst.get_animation_asset()
    except Exception:
        asset = "?"
s = m.get_socket_location("LeftArm"); e = m.get_socket_location("LeftForeArm")
d = e - s
elev = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
print("LEON mode %s inst %s asset %s armElev %.0f dil %.2f vis %s" % (m.get_animation_mode(), inst.get_class().get_name() if inst else None,
      asset.get_name() if hasattr(asset, "get_name") else asset, elev, pawn.get_editor_property("custom_time_dilation"), m.is_visible()))
# [AI] 끝
