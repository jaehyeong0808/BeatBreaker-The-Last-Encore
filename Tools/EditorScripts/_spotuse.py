# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
sp = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBInteractSpot) if abs(a.get_actor_location().x - 11930) < 1][0]
print("prompt", sp.get_editor_property("prompt_text"), "| required", sp.get_editor_property("required_flags"), "| beat", sp.get_editor_property("beat_mode"))
for n in ("is_available", "use"):
    print(n, hasattr(sp, n))
try:
    print("available", sp.is_available(story))
    sp.use(story)
    print("used; line:", story.get_current_line_text())
except Exception as e:
    print("err", e)
# [AI] 끝
