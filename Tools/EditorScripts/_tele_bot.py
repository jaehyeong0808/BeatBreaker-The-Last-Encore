# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE bot for the teleport shockwave check (37장): fights LABEL without unlocking R, attacks in gaps, dodges strikes,
# and PAUSES the game on teleport moves (just after the blink, then just after the shockwave) so winshot.ps1 can
# grab the frame. CMD: start | resume | stat | stop
CMD = "__CMD__"
LABEL = "__LABEL__"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
B = getattr(builtins, "_bb_tbot", None)


def lab(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight):
        if a.get_actor_label() == label:
            return a
    return None


if CMD == "start":
    if B and B.get("h"):
        unreal.unregister_slate_post_tick_callback(B["h"])
    f = lab(LABEL)
    st = {"t": 0.0, "lastdodge": -9.0, "lastatk": -9.0, "log": [], "f": f, "prev": None, "blink": -1.0,
          "paused": False, "pauses": 0, "hp": 100.0, "dodge": True, "noatk": True}

    def tick(dt):
        try:
            if st["paused"]:
                return
            st["t"] += dt
            fi = st["f"]
            s = fi.get_state_name()
            o = fi.get_editor_property("opponent")
            p = o.get_actor_location()
            # teleport visuals: purple zone disc (telegraph) and the blast ring (blink burst, then the shockwave)
            zd = fi.get_editor_property("zone_disc").is_visible()
            br = fi.get_editor_property("blast_ring").is_visible()
            ev = None
            if zd and not st.get("zd"):
                st["zdt"] = st["t"]
            if zd and st.get("zdt") is not None and st["t"] - st["zdt"] > 0.35 and st.get("zdshot") != st["zdt"]:
                st["zdshot"] = st["zdt"]; ev = "telegraph"
            if br and not st.get("br"):
                st["brt"] = st["t"]; st["blink"] = st["t"]
                st["log"].append("%.2f BLAST ring on (opp at %.0f,%.0f)" % (st["t"], p.x, p.y))
            if br and st.get("brt") is not None and st["t"] - st["brt"] > 0.1 and st.get("brshot") != st["brt"]:
                st["brshot"] = st["brt"]; ev = "blast"
            st["zd"], st["br"] = zd, br
            if ev and st["pauses"] < 12:
                unreal.GameplayStatics.set_game_paused(w, True)
                st["paused"] = True; st["pauses"] += 1
                st["log"].append("%.2f PAUSED %s" % (st["t"], ev))
                st["prev"] = p
                return
            st["prev"] = p
            hp = fi.get_player_health()
            if hp < st["hp"] - 0.5:
                st["log"].append("%.2f HIT hp %.0f (since blink %.2f)" % (st["t"], hp, st["t"] - st["blink"]))
            st["hp"] = hp
            if s != "Fight":
                return
            ttn = fi.get_time_to_next_strike()
            sinceblink = st["t"] - st["blink"]
            if 0.05 < sinceblink < 0.2 and st.get("blastpaused") != st["blink"] and ttn > 0.3:
                pass
            # shockwave frame: 0.15 s after the purple zone disc is cleared by the strike
            if st.get("zdoff") is None and not zd and st.get("zdwas"):
                st["zdoff"] = st["t"]
            st["zdwas"] = zd
            if st.get("zdoff") is not None and st["t"] - st["zdoff"] > 0.15:
                st["zdoff"] = None
                if br and st["pauses"] < 12:
                    unreal.GameplayStatics.set_game_paused(w, True)
                    st["paused"] = True; st["pauses"] += 1
                    st["log"].append("%.2f PAUSED shockwave+0.15" % st["t"])
                    return
            # player: dodge only if asked, otherwise take the teleport blow to show the hit
            if (st["dodge"] or not zd) and 0.0 < ttn < 0.11 and st["t"] - st["lastdodge"] > 0.5:
                fi.press_dodge(); st["lastdodge"] = st["t"]
            elif not st["noatk"] and (ttn < 0 or ttn > 0.7) and st["t"] - st["lastatk"] > 0.45 and st["t"] - st["lastdodge"] > 0.4:
                fi.press_attack(); st["lastatk"] = st["t"]
            if int(st["t"]) != int(st["t"] - dt) and int(st["t"]) % 5 == 0:
                st["log"].append("%d:%s sec%d hp%.0f opp%.0f R%s" % (int(st["t"]), s, fi.get_section_index(), hp, fi.get_opponent_health_value(), fi.is_ultimate_unlocked()))
        except Exception as e:
            if len(st["log"]) < 300:
                st["log"].append("ERR " + str(e))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    builtins._bb_tbot = st
    f.start_fight()
    try:
        f.skip_intro()
    except Exception as e:
        print("skip_intro", e)
    print("TBOT started", f.get_state_name(), "unlocked", f.is_ultimate_unlocked())
elif CMD == "nododge":
    B["dodge"] = False
    print("dodge off")
elif CMD == "resume":
    unreal.GameplayStatics.set_game_paused(w, False)
    B["paused"] = False
    print("resumed t=%.2f" % B["t"])
elif CMD == "stat":
    print("TBOT t=%.1f paused=%s state=%s opp=%.0f hp=%.0f" % (B["t"], B["paused"], B["f"].get_state_name(), B["f"].get_opponent_health_value(), B["f"].get_player_health()))
    print("\n".join(B["log"][-40:]))
elif CMD == "stop":
    if B and B.get("h"):
        unreal.unregister_slate_post_tick_callback(B["h"])
        B["h"] = None
    unreal.GameplayStatics.set_game_paused(w, False)
    print("TBOT stopped")
# [AI] 끝
