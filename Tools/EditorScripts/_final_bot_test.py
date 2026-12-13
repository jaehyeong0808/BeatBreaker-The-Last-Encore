# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE bot for Fight_Final (2 vs 1): dodges before every strike, attacks in the gaps; logs who attacks, where the
# two performers stand around Leon, hurts, state and song progress. CMD: start | stat | shot | stop.
CMD = "__CMD__"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
B = getattr(builtins, "_bb_fbot", None)


def lab(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_actor_label() == label:
            return a
    return None


if CMD == "start":
    if B and B.get("h"):
        unreal.unregister_slate_post_tick_callback(B["h"])
    f = lab("Fight_Final")
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    st = {"t": 0.0, "lastdodge": -9.0, "lastatk": -9.0, "log": [], "dodges": 0, "f": f, "prevhp": None, "hurts": 0,
          "eve": lab("Eve_StandIn"), "kane": lab("Kane_StandIn"), "pawn": pawn, "prevttn": 9.0}

    def tick(dt):
        try:
            st["t"] += dt
            fi = st["f"]
            s = fi.get_state_name()
            ttn = fi.get_time_to_next_strike()
            hp = fi.get_player_health()
            if st["prevhp"] is not None and hp < st["prevhp"] - 0.01:
                st["hurts"] += 1
                st["log"].append("%.1f HURT hp %.0f" % (st["t"], hp))
            st["prevhp"] = hp
            if s == "Fight":
                if 0.0 < ttn < 0.11 and st["t"] - st["lastdodge"] > 0.5:
                    fi.press_dodge()
                    st["lastdodge"] = st["t"]
                    st["dodges"] += 1
                    p = st["pawn"].get_actor_location()
                    e = st["eve"].get_actor_location()
                    k = st["kane"].get_actor_location()
                    st["log"].append("%.1f STRIKE  eve %.0f cm  kane %.0f cm" % (st["t"], (e - p).length(), (k - p).length()))
                elif (ttn < 0 or ttn > 0.7) and st["t"] - st["lastatk"] > 0.45 and st["t"] - st["lastdodge"] > 0.4:
                    fi.press_attack()
                    st["lastatk"] = st["t"]
            if int(st["t"]) != int(st["t"] - dt) and int(st["t"]) % 3 == 0:
                st["log"].append("%d:%s hp%.0f sc%d" % (int(st["t"]), s, hp, fi.get_score_value()))
        except Exception as e:
            if len(st["log"]) < 200:
                st["log"].append("ERR " + str(e))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    builtins._bb_fbot = st
    story = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    f.start_fight()
    print("FBOT started", f.get_state_name())
elif CMD == "stat":
    print("FBOT t=%.1f dodges=%d hurts=%d state=%s rank=%s" % (B["t"], B["dodges"], B["hurts"], B["f"].get_state_name(), B["f"].get_rank_value()))
    print("\n".join(B["log"][-120:]))
elif CMD == "shot":
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")
    print("shot")
elif CMD == "stop":
    if B and B.get("h"):
        unreal.unregister_slate_post_tick_callback(B["h"])
        B["h"] = None
    print("FBOT stopped")
# [AI] 끝
