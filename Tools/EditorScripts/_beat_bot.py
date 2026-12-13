# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Test: during PIE press attack COUNT times every PERIOD seconds (in-game timing, no remote-call delay),
# and take UI screenshots ("shot showui") SHOT_DELAY after the presses listed in SHOTS.
PERIOD = __PERIOD__
COUNT = __COUNT__
SHOTS = __SHOTS__
SHOT_DELAY = 0.08
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
st = {"t": 0.0, "n": 0, "shot": -1.0, "h": None}
def tick(dt):
    st["t"] += dt
    if st["n"] < COUNT and st["t"] >= st["n"] * PERIOD:
        story.press_attack()
        st["n"] += 1
        if st["n"] in SHOTS:
            st["shot"] = st["t"] + SHOT_DELAY
    if st["shot"] >= 0 and st["t"] >= st["shot"]:
        st["shot"] = -1.0
        unreal.SystemLibrary.execute_console_command(w, "shot showui")
    if st["n"] >= COUNT and st["shot"] < 0:
        unreal.unregister_slate_post_tick_callback(st["h"])
st["h"] = unreal.register_slate_post_tick_callback(tick)
print("beat bot", PERIOD, COUNT, SHOTS)
# [AI] 끝
