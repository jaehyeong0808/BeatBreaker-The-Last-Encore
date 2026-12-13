# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("saved dirty:", ok)
unreal.SystemLibrary.quit_editor()
# [AI] 끝
