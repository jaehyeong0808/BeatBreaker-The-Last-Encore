# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Test: press Tab (skip) now, then take UI screenshots ("shot showui") at the given seconds afterwards (in-game timing).
SHOTS = [3.2, 3.9, 4.6, 5.3, 6.0]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
st = {"t": 0.0, "i": 0, "h": None}
story.press_skip()
def tick(dt):
    st["t"] += dt
    if st["i"] < len(SHOTS) and st["t"] >= SHOTS[st["i"]]:
        unreal.SystemLibrary.execute_console_command(w, "shot showui")
        unreal.log("TIMEDSHOT %.2f line=%s" % (st["t"], story.get_current_line_text()[:30]))
        st["i"] += 1
    if st["i"] >= len(SHOTS):
        unreal.unregister_slate_post_tick_callback(st["h"])
st["h"] = unreal.register_slate_post_tick_callback(tick)
# [AI] 끝
