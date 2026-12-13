# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# PIE (L_E), 2026-12-05 v2: plays the practice-robot rehearsal by itself (explanations skipped with PressConfirm after
# a moment, attacks on the beat, dodges on strikes, BEAT BREAK notes on their beats) and logs TUT2 ...;
# screenshots with UI in Saved\Screenshots\WindowsEditor. At the end checks that Leon's movement input is free again.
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
BEAT = 60.0 / 134.0
st = {"t": 0.0, "key": None, "stage_t": 0.0, "phase_t": 0.0, "h": None, "shots": set(), "pressed_beat": -999,
      "armed": True, "note_pressed": set(), "hp": 100.0, "done_t": None, "won_t": None, "breaks": 0}


def shot(tag):
    if tag in st["shots"]:
        return
    st["shots"].add(tag)
    unreal.SystemLibrary.execute_console_command(w, "Shot showui")
    unreal.log("TUT2 shot %s t=%.1f" % (tag, st["t"]))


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
            unreal.log("TUT2 t=%.1f stage %d phase %d state %s leon %.0f robot %.0f score %d gauge %.2f" % (
                t, s, ph, state, f.get_player_health(), f.get_opponent_health_value(), f.get_score_value(), f.get_break_gauge_value()))
        since = t - st["phase_t"]
        hp = f.get_player_health()
        if hp < st["hp"]:
            unreal.log("TUT2 t=%.1f HURT %.0f -> %.0f" % (t, st["hp"], hp))
        st["hp"] = hp

        if state == "Fight":
            if ph == 0:
                # Explanation: the robot must stand still (no strike planned); screenshot, then skip.
                if since > 1.0:
                    shot("explain%d" % s)
                    ts = f.get_time_to_next_strike()
                    if ts >= 0:
                        unreal.log("TUT2 ERROR strike planned during explanation (stage %d)" % s)
                if since > (3.5 if s == 1 else 1.8):
                    f.press_confirm()
                return
            if since > 2.5:
                shot("practice%d" % s)

            # BEAT BREAK running: press each note's key on its beat.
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
                            f.press_confirm()
                        else:
                            f.press_skill(0)
                        unreal.log("TUT2 t=%.2f break note %s at %+.3f" % (t, key, tn))
                if 0.2 < tn < 0.3:
                    shot("break%d" % st["breaks"])
                return
            if f.get_break_gauge_value() >= 1.0 and s in (5, 6):
                st["breaks"] += 1
                f.press_skill(0)
                unreal.log("TUT2 t=%.1f BEAT BREAK start (gauge full)" % t)
                return

            # Dodge strikes (stages 3, 6).
            ts = f.get_time_to_next_strike()
            if ts < 0 or ts > 0.3:
                st["armed"] = True
            if 0 <= ts < 0.06 and st["armed"]:
                st["armed"] = False
                f.press_dodge()
                unreal.log("TUT2 t=%.1f dodge %.3f s before strike" % (t, ts))
                return
            if 0 <= ts < 0.6:
                return

            # Attack on the beat: press ~15 ms before the beat.
            pos = story.get_beat_position_f()
            nxt = math.floor(pos) + 1
            to_next = (nxt - pos) * BEAT
            if to_next < 0.02 and nxt != st["pressed_beat"]:
                st["pressed_beat"] = nxt
                f.press_attack()

        if state == "Won":
            if st["won_t"] is None:
                st["won_t"] = t
                unreal.log("TUT2 t=%.1f WON score %d rank %s" % (t, f.get_score_value(), f.get_rank_value()))
            if t - st["won_t"] > 2.4:
                shot("result")
        if state in ("Done", "Idle") and st["won_t"] is not None:
            if st["done_t"] is None:
                st["done_t"] = t
            if t - st["done_t"] > 1.5:
                unreal.log("TUT2 end t=%.1f state %s move_ignored %s look_ignored %s score %d rank %s" % (
                    t, state, pc.is_move_input_ignored(), pc.is_look_input_ignored(), f.get_score_value(), f.get_rank_value()))
                shot("after")
                unreal.unregister_slate_post_tick_callback(st["h"])
        if t > 260 or state in ("Down", "Retry"):
            unreal.log("TUT2 stop t=%.1f stage %d state %s" % (t, s, state))
            unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception as ex:
        unreal.log("TUT2 error %s" % ex)
        unreal.unregister_slate_post_tick_callback(st["h"])


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("TUT2 armed")
# [AI] 끝
