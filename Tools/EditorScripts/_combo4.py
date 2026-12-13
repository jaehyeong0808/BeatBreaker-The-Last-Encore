# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math, builtins
# PIE: starts Fight___LABEL__ and presses attack on 4 beats in a row as soon as the fight is on (Leon's 4-hit combo:
# the 4th is the finisher). Logs COMBO4 with the clock of each press. For a frame burst with winshot.ps1.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
f = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight) if a.get_actor_label() == "__LABEL__"][0]
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
old = getattr(builtins, "_bb_c4", None)
if old and old.get("h"):
    unreal.unregister_slate_post_tick_callback(old["h"])
st = {"t": 0.0, "n": 0, "last": -999, "h": None}


def tick(dt):
    st["t"] += dt
    if f.get_state_name() != "Fight" or st["n"] >= 4:
        if st["n"] >= 4 and st["t"] > st.get("end", 1e9):
            unreal.unregister_slate_post_tick_callback(st["h"])
        return
    pos = story.get_beat_position_f()
    nxt = math.floor(pos) + 1
    bpm = __BPM__
    if (nxt - pos) * 60.0 / bpm < 0.02 and nxt != st["last"]:
        st["last"] = nxt
        st["n"] += 1
        f.press_attack()
        unreal.log("COMBO4 press %d t=%.2f beat %d" % (st["n"], st["t"], nxt))
        if st["n"] == 4:
            st["end"] = st["t"] + 3.0


st["h"] = unreal.register_slate_post_tick_callback(tick)
builtins._bb_c4 = st
f.start_fight()
f.skip_intro()
print("COMBO4 armed")
# [AI] 끝
