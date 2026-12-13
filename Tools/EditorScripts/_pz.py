# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print('pawn z', unreal.GameplayStatics.get_player_controller(w, 0).get_controlled_pawn().get_actor_location())
# [AI] 끝
