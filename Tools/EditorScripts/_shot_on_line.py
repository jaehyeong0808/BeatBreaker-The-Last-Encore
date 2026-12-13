# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE: wait (per-frame callback) until the current story line contains __SUB__, then take a 3D shot and a UI shot.
SUB, NAME, DELAY = "__SUB__", "__NAME__", __DELAY__
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
state = {"t": None, "h": None, "frames": 0}


def tick(dt):
    state["frames"] += 1
    try:
        txt = story.get_current_line_text()
    except Exception:
        txt = ""
    if state["t"] is None and SUB in txt:
        state["t"] = 0.0
    if state["t"] is not None:
        state["t"] += dt
        if state["t"] >= DELAY:
            unreal.SystemLibrary.execute_console_command(w, "HighResShot 1280x720 filename=C:/UE/BeatBreaker/Asset_Test/Saved/Shots/%s.png" % NAME)
            unreal.SystemLibrary.execute_console_command(w, "shot showui")
            unreal.log("SHOTLINE taken %s" % NAME)
            unreal.unregister_slate_post_tick_callback(state["h"])
    elif state["frames"] > 3000:
        unreal.log("SHOTLINE timeout %s" % NAME)
        unreal.unregister_slate_post_tick_callback(state["h"])


state["h"] = unreal.register_slate_post_tick_callback(tick)
print("SHOTLINE armed", NAME)
# [AI] 끝
