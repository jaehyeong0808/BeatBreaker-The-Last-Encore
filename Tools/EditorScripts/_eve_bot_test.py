# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE bot for Fight_Eve: dodges just before every strike, attacks in the gaps; logs HP / state / hurts.
CMD = "__CMD__"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
B = getattr(builtins, "_bb_bot", None)


def find_fight():
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight):
        if a.get_actor_label() == "Fight_Eve" or "Eve" in a.get_name():
            return a
    return None


if CMD == "start":
    if B and B.get("h"):
        unreal.unregister_slate_post_tick_callback(B["h"])
    f = find_fight()
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    spot = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "Spot_RehearsalStart"]
    if spot:
        pawn.set_actor_location(spot[0].get_actor_location() + unreal.Vector(0, 0, 100), False, True)
    st = {"t": 0.0, "lastdodge": -9.0, "lastatk": -9.0, "hp": [], "log": [], "dodges": 0, "f": f, "prevhp": None, "hurts": 0, "mode": "__MODE__"}

    def tick(dt):
        try:
            st["t"] += dt
            fi = st["f"]
            s = fi.get_state_name()
            ttn = fi.get_time_to_next_strike()
            hp = fi.get_player_health()
            if st["prevhp"] is not None and hp < st["prevhp"] - 0.01:
                st["hurts"] += 1
                st["log"].append("%.1f HURT %.0f->%.0f sec%d" % (st["t"], st["prevhp"], hp, fi.get_section_index()))
            st["prevhp"] = hp
            if s == "Fight" and st["mode"] == "bot":
                if 0.0 < ttn < 0.11 and st["t"] - st["lastdodge"] > 0.5:
                    fi.press_dodge()
                    st["lastdodge"] = st["t"]
                    st["dodges"] += 1
                elif (ttn < 0 or ttn > 0.7) and st["t"] - st["lastatk"] > 0.45 and st["t"] - st["lastdodge"] > 0.4:
                    fi.press_attack()
                    st["lastatk"] = st["t"]
            if int(st["t"]) != int(st["t"] - dt):
                st["hp"].append("%d:%s s%d hp%.0f opp%.0f sc%d" % (int(st["t"]), s, fi.get_section_index(), hp, fi.get_opponent_health_value(), fi.get_score_value()))
        except Exception as e:
            st["log"].append("ERR " + str(e))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    builtins._bb_bot = st
    f.start_fight()
    f.skip_intro()
    print("BOT started", f.get_actor_label(), f.get_state_name())
elif CMD == "stat":
    print("BOT t=%.1f dodges=%d hurts=%d" % (B["t"], B["dodges"], B["hurts"]))
    print("HP", " | ".join(B["hp"][-80:]))
    print("LOG", " | ".join(B["log"][-60:]))
elif CMD == "stop":
    if B and B.get("h"):
        unreal.unregister_slate_post_tick_callback(B["h"])
        B["h"] = None
    print("BOT stopped")
# [AI] 끝
