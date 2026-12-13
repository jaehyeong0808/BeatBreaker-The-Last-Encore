# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
print("prompt before", story.get_current_prompt())
story.set_flag("aux_on")
print("prompt after aux_on:", story.get_current_prompt())
story.press_interact()
print("line:", story.get_current_line_text())
# [AI] 끝
