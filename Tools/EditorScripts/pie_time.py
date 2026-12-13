# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("game time", unreal.GameplayStatics.get_time_seconds(w) if w else None, "real", unreal.GameplayStatics.get_real_time_seconds(w) if w else None, "paused", unreal.GameplayStatics.is_game_paused(w) if w else None)
# [AI] 끝
