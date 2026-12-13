# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# PIE (L_E), 2026-12-07 v3: plays the rehearsal (8 stages now, stage 6 = R ENCORE) by itself and logs TUT3 ...
# Also checks the gating: in stage 1 (attack practice) it presses right-click and Q once; Leon must not dash
# (dodge not taught yet) - logged as "GATE dodge moved N cm".
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
f = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight) if a.get_actor_label() == "Fight_Rehearsal"][0]
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
tp = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.TargetPoint) if a.get_actor_label() == "TP_LeonRehearsal"][0]
pawn.set_actor_location(tp.get_actor_location() + unreal.Vector(0, 0, 100), False, True)
f.start_fight()
f.skip_intro()
st = {"t": 0.0, "key": None, "phase_t": 0.0, "h": None, "pressed_beat": -999, "armed": True, "note_pressed": set(),
      "hp": 100.0, "done_t": None, "won_t": None, "breaks": 0, "gate": 0, "gate_pos": None, "gate_t": 0.0, "encore": False}


def tick(dt):
    st["t"] += dt
    t = st["t"]
    try:
        s = f.get_tutorial_stage()
        ph = f.get_tutorial_phase()
        state = f.get_state_name()
        if (s, ph) != st["key"]:
            st["key"] = (s, ph)
            st["phase_t"] = t
            unreal.log("TUT3 t=%.1f stage %d phase %d state %s score %d gauge %.2f R %s" % (
                t, s, ph, state, f.get_score_value(), f.get_break_gauge_value(), f.is_ultimate_unlocked()))
        since = t - st["phase_t"]
        hp = f.get_player_health()
        if hp < st["hp"]:
            unreal.log("TUT3 t=%.1f HURT %.0f -> %.0f" % (t, st["hp"], hp))
        st["hp"] = hp
        if f.is_encore_running() and not st["encore"]:
            unreal.log("TUT3 t=%.1f ENCORE running (stage %d)" % (t, s))
        st["encore"] = f.is_encore_running()

        if state == "Fight":
            if ph == 0:
                if since > 1.8:
                    f.press_confirm()
                return
            # Gate check in stage 1 practice: right-click must not dash yet.
            if s == 1 and st["gate"] == 0 and since > 1.5:
                st["gate"] = 1
                st["gate_pos"] = pawn.get_actor_location()
                st["gate_t"] = t
                f.press_dodge()
                f.press_skill(0)
                return
            if st["gate"] == 1 and t - st["gate_t"] > 0.4:
                st["gate"] = 2
                d = (pawn.get_actor_location() - st["gate_pos"]).length()
                unreal.log("TUT3 GATE dodge in stage 1: moved %.0f cm, break running %s" % (d, f.is_break_running()))

            if f.is_break_running():
                key = f.get_next_break_key()
                tn = f.get_time_to_next_break_note()
                if key and -0.03 <= tn <= 0.012:
                    tag = (st["breaks"], key, round(t, 0))
                    if tag not in st["note_pressed"]:
                        st["note_pressed"].add(tag)
                        if key == "LMB":
                            f.press_attack()
                        elif key == "RMB":
                            f.press_dodge()
                        elif key == "Q":
                            f.press_skill(0)
                        elif key == "R":
                            f.press_skill(2)
                        unreal.log("TUT3 t=%.2f break note %s at %+.3f" % (t, key, tn))
                return
            if f.get_break_gauge_value() >= 1.0 and s >= 5:
                st["breaks"] += 1
                f.press_skill(0)
                unreal.log("TUT3 t=%.1f BEAT BREAK start (gauge full, stage %d, R %s)" % (t, s, f.is_ultimate_unlocked()))
                return

            ts = f.get_time_to_next_strike()
            if ts < 0 or ts > 0.3:
                st["armed"] = True
            if 0 <= ts < 0.06 and st["armed"]:
                st["armed"] = False
                f.press_dodge()
                return
            if 0 <= ts < 0.6:
                return
            pos = story.get_beat_position_f()
            nxt = math.floor(pos) + 1
            bps = 60.0 / 134.0
            if (nxt - pos) * bps < 0.02 and nxt != st["pressed_beat"]:
                st["pressed_beat"] = nxt
                f.press_attack()

        if state == "Won":
            if st["won_t"] is None:
                st["won_t"] = t
                unreal.log("TUT3 t=%.1f WON score %d rank %s" % (t, f.get_score_value(), f.get_rank_value()))
        if state in ("Done", "Idle") and st["won_t"] is not None:
            unreal.log("TUT3 end t=%.1f state %s move_ignored %s" % (t, state, pc.is_move_input_ignored()))
            unreal.unregister_slate_post_tick_callback(st["h"])
        if t > 300 or state in ("Down", "Retry"):
            unreal.log("TUT3 stop t=%.1f stage %d state %s" % (t, s, state))
            unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception as ex:
        unreal.log("TUT3 error %s" % ex)
        unreal.unregister_slate_post_tick_callback(st["h"])


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("TUT3 armed")
# [AI] 끝
