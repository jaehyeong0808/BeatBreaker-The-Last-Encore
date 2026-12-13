# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_all_dirty_levels()
unreal.EditorAssetLibrary.save_directory('/Game/BeatBreaker', only_if_is_dirty=True, recursive=True)
print('saved')
# [AI] 끝
