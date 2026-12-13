# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Prints the reunion actors' flags and where Kane/Eve stand-ins get moved (editor world).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for n in ("Act_Reunion1", "Act_Reunion2", "Act_Reunion3", "Act_KaneDefeated", "Act_RecordReplay"):
    a = acts.get(n)
    if not a:
        print(n, "missing"); continue
    out = [n]
    for p in ("required_flags", "start_flag", "flags_to_set", "done_flags", "move_actor", "move_target", "player_target"):
        try:
            v = a.get_editor_property(p)
            if hasattr(v, "get_actor_label"):
                v = "%s@%s" % (v.get_actor_label(), v.get_actor_location())
            out.append("%s=%s" % (p, v))
        except Exception:
            pass
    print(" | ".join(str(x) for x in out))
for n in ("Kane_StandIn", "Eve_StandIn"):
    a = acts[n]
    print(n, a.get_actor_location(), a.get_actor_rotation().yaw)
for n, a in acts.items():
    if n.startswith("TP_") and ("Kane" in n or "Eve" in n or "Reu" in n or "Rion" in n):
        print(n, a.get_actor_location(), a.get_actor_rotation().yaw)
# [AI] 끝
