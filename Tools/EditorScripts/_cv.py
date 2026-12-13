# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for c in 'r.Shadow.Virtual.Cache 1'.split(';'):
    unreal.SystemLibrary.execute_console_command(w, c)
print('cvar', 'r.Shadow.Virtual.Cache 1')
# [AI] 끝
