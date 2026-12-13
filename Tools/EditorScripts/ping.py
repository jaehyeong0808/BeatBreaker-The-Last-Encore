# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
w = unreal.EditorLevelLibrary.get_editor_world()
print("PING OK", unreal.SystemLibrary.get_engine_version(), w.get_name() if w else None)
print("BBStorySubsystem class:", hasattr(unreal, "BBStorySubsystem"), "BBFlagAction:", hasattr(unreal, "BBFlagAction"))
# [AI] 끝
