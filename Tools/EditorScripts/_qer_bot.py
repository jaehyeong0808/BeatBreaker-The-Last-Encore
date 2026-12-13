# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE bot for the R ENCORE: unlocks R, fights Kane (dodge strikes, attack gaps), fires BEAT BREAK when the gauge is full,
# hits every break note on its beat (LMB/RMB/Q/R) and takes screenshots around the R ring and the ENCORE blows.
# CMD: start | stat | stop
CMD = "__CMD__"
LABEL = "__LABEL__"
SHOTS = False  # in-engine screenshots stall a frame; Tools\ZoneA\winshot.ps1 grabs the editor window from outside instead
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
B = getattr(builtins, "_bb_qbot", None)


def lab(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight):
        if a.get_actor_label() == label:
            return a
    return None


def shot(st, tag):
    if SHOTS:
        unreal.SystemLibrary.execute_console_command(w, "Shot showui")
    st["log"].append("%.2f SHOT %s" % (st["t"], tag))


if CMD == "start":
    if B and B.get("h"):
        unreal.unregister_slate_post_tick_callback(B["h"])
    f = lab(LABEL)
    f.set_ultimate_unlocked(True)
    st = {"t": 0.0, "lastdodge": -9.0, "lastatk": -9.0, "log": [], "f": f, "frames": 0, "pressed": None,
          "breaks": 0, "enc": -1.0, "shots": 0, "prevbreak": False, "prevenc": False, "nextshot": 0.0}

    def tick(dt):
        try:
            st["t"] += dt
            st["frames"] += 1
            fi = st["f"]
            s = fi.get_state_name()
            br = fi.is_break_running()
            enc = fi.is_encore_running()
            if br and not st["prevbreak"]:
                st["breaks"] += 1
                st["log"].append("%.2f BREAK start #%d" % (st["t"], st["breaks"]))
                st["pressed"] = None
            if not br and st["prevbreak"]:
                st["log"].append("%.2f BREAK end score %d opp %.0f" % (st["t"], fi.get_score_value(), fi.get_opponent_health_value()))
            if enc and not st["prevenc"]:
                st["enc"] = st["t"]
                st["nextshot"] = st["t"] + 0.05
                st["log"].append("%.2f ENCORE running" % st["t"])
            if not enc and st["prevenc"]:
                st["log"].append("%.2f ENCORE over opp %.0f" % (st["t"], fi.get_opponent_health_value()))
            st["prevbreak"], st["prevenc"] = br, enc
            if enc and st["t"] >= st["nextshot"] and st["shots"] < 10:
                st["shots"] += 1
                st["nextshot"] = st["t"] + 0.22
                shot(st, "encore%d" % st["shots"])
            sec = fi.get_section_index()
            if sec != st.get("sec"):
                st["sec"] = sec
                st["log"].append("%.2f SECTION %d (%s) opp %.0f" % (st["t"], sec, s, fi.get_opponent_health_value()))
            if s != "Fight":
                return
            if br:
                key = fi.get_next_break_key()
                ttn = fi.get_time_to_next_break_note()
                ident = (key, round(ttn + st["t"], 1))
                if key and 0.0 <= ttn <= dt * 1.5 and st["pressed"] != ident:
                    st["pressed"] = ident
                    if key == "LMB":
                        fi.press_attack()
                    elif key == "RMB":
                        fi.press_dodge()
                    elif key == "Q":
                        fi.press_skill(0)
                    elif key == "R":
                        fi.press_skill(2)
                    st["log"].append("%.2f press %s ttn %.3f dt %.3f" % (st["t"], key, ttn, dt))
                if key in ("Q", "R") and st.get("ring" + key) is None and 0.25 < ttn < 0.45:
                    st["ring" + key] = 1
                    shot(st, key + "ring")
                return
            if fi.get_break_gauge_value() >= 1.0:
                fi.press_skill(0)
                return
            ttn = fi.get_time_to_next_strike()
            if 0.0 < ttn < 0.11 and st["t"] - st["lastdodge"] > 0.5:
                fi.press_dodge()
                st["lastdodge"] = st["t"]
            elif (ttn < 0 or ttn > 0.7) and st["t"] - st["lastatk"] > 0.45 and st["t"] - st["lastdodge"] > 0.4:
                fi.press_attack()
                st["lastatk"] = st["t"]
            if int(st["t"]) != int(st["t"] - dt) and int(st["t"]) % 5 == 0:
                st["log"].append("%d:%s hp%.0f opp%.0f g%.2f fps%.0f R%s" % (int(st["t"]), s, fi.get_player_health(), fi.get_opponent_health_value(), fi.get_break_gauge_value(), 1.0 / max(dt, 1e-3), fi.is_ultimate_unlocked()))
            # opponent anim (steps while moving?)
            try:
                o = fi.get_editor_property("opponent")
                m = o.get_component_by_class(unreal.SkeletalMeshComponent)
                inst = m.get_anim_instance()
                an = inst.get_animation_asset().get_name() if inst and hasattr(inst, "get_animation_asset") and inst.get_animation_asset() else "?"
                if an != st.get("oppanim"):
                    st["oppanim"] = an
                    st["log"].append("%.2f OPP anim %s" % (st["t"], an))
            except Exception as e:
                if not st.get("animerr"):
                    st["animerr"] = 1
                    st["log"].append("animERR " + str(e))
        except Exception as e:
            if len(st["log"]) < 300:
                st["log"].append("ERR " + str(e))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    builtins._bb_qbot = st
    f.start_fight()
    try:
        f.skip_intro()
    except Exception as e:
        print("skip_intro", e)
    print("QBOT started", f.get_state_name(), "unlocked", f.is_ultimate_unlocked())
elif CMD == "stat":
    print("QBOT t=%.1f frames=%d fps=%.0f breaks=%d state=%s opp=%.0f hp=%.0f" % (B["t"], B["frames"], B["frames"] / max(B["t"], 0.01), B["breaks"], B["f"].get_state_name(), B["f"].get_opponent_health_value(), B["f"].get_player_health()))
    print("\n".join(B["log"][-80:]))
elif CMD == "stop":
    if B and B.get("h"):
        unreal.unregister_slate_post_tick_callback(B["h"])
        B["h"] = None
    print("QBOT stopped")
# [AI] 끝
