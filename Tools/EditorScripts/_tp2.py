# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
p = pc.get_controlled_pawn()
p.set_actor_location_and_rotation(unreal.Vector(11930, -1900, 260), unreal.Rotator(0, 0, -90), False, True)
pc.set_control_rotation(unreal.Rotator(0, -10, -90))
print("tp", p.get_actor_location())
# [AI] 끝
