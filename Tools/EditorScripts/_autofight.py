# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE: auto-play a beat fight for SECS seconds (attack every beat, skills Q/E/R when possible) to reach later sections.
LABEL, SECS, BEAT = "__LABEL__", __SECS__, __BEAT__
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
f = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight) if a.get_actor_label() == LABEL][0]
st = {"t": 0.0, "next": 0.0, "k": 0, "h": None, "sec": -1}


def tick(dt):
    st["t"] += dt
    try:
        s = f.get_section_index()
        if s != st["sec"]:
            st["sec"] = s
            unreal.log("AUTOFIGHT t=%.1f section %d state %s opp %.0f leon %.0f" % (st["t"], s, f.get_state_name(), f.get_opponent_health_value(), f.get_player_health()))
        if st["t"] >= st["next"]:
            st["next"] += BEAT
            st["k"] += 1
            if st["k"] % 8 == 0:
                f.press_skill((st["k"] // 8) % 3)
            else:
                f.press_attack()
        if st["t"] > SECS or f.get_state_name() in ("Done", "Idle"):
            unreal.log("AUTOFIGHT end t=%.1f section %d state %s opp %.0f leon %.0f" % (st["t"], f.get_section_index(), f.get_state_name(), f.get_opponent_health_value(), f.get_player_health()))
            unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception as e:
        unreal.log("AUTOFIGHT error %s" % e)
        unreal.unregister_slate_post_tick_callback(st["h"])


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("AUTOFIGHT armed", LABEL)
# [AI] 끝
