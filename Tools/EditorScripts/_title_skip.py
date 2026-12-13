# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for d in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBTitleDirector):
    d.skip_to_play(); print('title skipped')
# [AI] 끝
