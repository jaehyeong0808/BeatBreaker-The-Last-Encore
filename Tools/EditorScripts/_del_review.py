# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n=0
for a in eas.get_all_level_actors():
    if str(a.get_folder_path())=='Review':
        eas.destroy_actor(a); n+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_all_dirty_levels()
print('review removed', n)
# [AI] 끝
