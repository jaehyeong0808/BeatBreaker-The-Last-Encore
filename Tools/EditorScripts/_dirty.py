# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
L = unreal.EditorLoadingAndSavingUtils
print("dirty maps", [p.get_name() for p in L.get_dirty_map_packages()])
print("dirty content", [p.get_name() for p in L.get_dirty_content_packages()])
# [AI] 끝
