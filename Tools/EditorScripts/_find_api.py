# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab == "Director_Lobby":
        for p in ("start_flags", "wait_for_flag", "skip_if_flag", "start_objective", "start_lines", "reset_story", "auto_walk_time"):
            try:
                v = a.get_editor_property(p)
                print(p, [str(x) for x in v] if isinstance(v, unreal.Array) and p != "start_lines" else (len(v) if p == "start_lines" else v))
            except Exception as e:
                print(p, "?", e)
    c = a.get_class().get_name()
    if c in ("BBStoryTrigger", "BBInteractSpot", "BBFlagAction") and a.get_actor_location().x < 9000:
        def g(n):
            try:
                return a.get_editor_property(n)
            except Exception:
                return None
        print(c, lab, a.get_actor_location(), "trig", g("trigger_flag"), "req", [str(x) for x in (g("required_flags") or [])], "sets", [str(x) for x in (g("flags_to_set") or [])])
# [AI] 끝
