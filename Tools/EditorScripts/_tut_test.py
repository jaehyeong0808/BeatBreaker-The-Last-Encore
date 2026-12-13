# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE (L_E): plays the practice-robot rehearsal by itself and logs it (TUT ...), screenshots with UI in
# Saved\Screenshots\WindowsEditor. Stage 2: the first strike is NOT dodged (must hurt, no counter), later strikes are
# dodged 0.06 s before impact (must be JUST -> echo counter on the next beat).
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
f = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight) if a.get_actor_label() == "Fight_Rehearsal"][0]
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
tp = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.TargetPoint) if a.get_actor_label() == "TP_LeonRehearsal"][0]
pawn.set_actor_location(tp.get_actor_location() + unreal.Vector(0, 0, 100), False, True)
f.start_fight()
f.skip_intro()
BEAT = 60.0 / 95.0
st = {"t": 0.0, "next": 0.0, "stage": -9, "h": None, "strikes": 0, "armed": True, "hp": 100.0, "shots": set(), "stage_t": 0.0, "echo": 0}


def shot(tag):
    if tag in st["shots"]:
        return
    st["shots"].add(tag)
    unreal.SystemLibrary.execute_console_command(w, "Shot showui")
    unreal.log("TUT shot %s t=%.1f" % (tag, st["t"]))


def tick(dt):
    st["t"] += dt
    try:
        s = f.get_tutorial_stage()
        state = f.get_state_name()
        if s != st["stage"]:
            st["stage"] = s
            st["stage_t"] = st["t"]
            unreal.log("TUT t=%.1f stage %d state %s leon %.0f robot %.0f" % (st["t"], s, state, f.get_player_health(), f.get_opponent_health_value()))
        hp = f.get_player_health()
        if hp < st["hp"]:
            unreal.log("TUT t=%.1f HURT %.0f -> %.0f (echo %d)" % (st["t"], st["hp"], hp, f.get_echo_stack_value()))
        st["hp"] = hp
        e = f.get_echo_stack_value()
        if e != st["echo"]:
            unreal.log("TUT t=%.1f echo %d -> %d" % (st["t"], st["echo"], e))
            if e > st["echo"]:
                st["shot_at"] = st["t"] + 0.3
            st["echo"] = e
        if st.get("shot_at") and st["t"] >= st["shot_at"]:
            st["shot_at"] = None
            shot("echo%d" % e)
        if state == "Fight" and s >= 2 and st["t"] >= st.get("pos_t", 0.0):
            st["pos_t"] = st["t"] + 0.25
            opp = f.get_editor_property("opponent")
            pc = unreal.GameplayStatics.get_player_controller(w, 0)
            pl = pawn.get_actor_location()
            ol = opp.get_actor_location() if opp else unreal.Vector()
            unreal.log("TUT pos t=%.2f leon (%.0f,%.0f) yaw %.0f  opp (%.0f,%.0f)  cam %.0f  dist %.0f" % (
                st["t"], pl.x, pl.y, pawn.get_actor_rotation().yaw, ol.x, ol.y, pc.get_control_rotation().yaw,
                ((pl.x - ol.x) ** 2 + (pl.y - ol.y) ** 2) ** 0.5))
        if state == "Fight":
            since = st["t"] - st["stage_t"]
            if s in (0, 1) and since > 1.5:
                shot("stage%d" % s)
            if s == 7 and since > 1.0:
                shot("stage7")
            if s >= 2:
                ts = f.get_time_to_next_strike()
                if ts < 0 or ts > 0.3:
                    st["armed"] = True
                if 0 <= ts < 0.07 and st["armed"]:
                    st["armed"] = False
                    st["strikes"] += 1
                    if st["strikes"] == 1:
                        unreal.log("TUT t=%.1f strike 1: no input (expect hurt, no counter)" % st["t"])
                    else:
                        f.press_dodge()
                        unreal.log("TUT t=%.1f strike %d: dodge %.3f s before impact" % (st["t"], st["strikes"], ts))
                    return
            if st["t"] >= st["next"]:
                st["next"] = st["t"] + BEAT
                ts = f.get_time_to_next_strike() if s >= 2 else -1
                if 0 <= ts < 0.5:
                    return   # keep free for the dodge
                if s in (4, 5, 6):
                    f.press_skill(s - 4)
                else:
                    f.press_attack()
        if st["t"] > 150 or state in ("Done", "Idle", "Won", "Down"):
            unreal.log("TUT end t=%.1f stage %d state %s leon %.0f robot %.0f" % (st["t"], s, state, f.get_player_health(), f.get_opponent_health_value()))
            if state in ("Won", "Down"):
                shot("end_" + state)
            if state != "Won":
                unreal.unregister_slate_post_tick_callback(st["h"])
            elif st["t"] > st.get("won_t", st["t"]) + 0:
                st.setdefault("won_t", st["t"])
                if st["t"] > st["won_t"] + 0.5:
                    unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception as ex:
        unreal.log("TUT error %s" % ex)
        unreal.unregister_slate_post_tick_callback(st["h"])


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("TUT armed")
# [AI] 끝
