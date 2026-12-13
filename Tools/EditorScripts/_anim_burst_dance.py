# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Set story flags and take HighResShots at fixed times afterwards, all inside the game (no remote-call delay).
# Edit FLAGS / SHOTS below (or copy). Shots: (seconds after the flags, file name in Saved/Captures/light).
FLAGS = ["stage_center_reached", "final_play"]
SHOTS = [(1.5, "anim_dance1"), (3.0, "anim_dance2"), (4.5, "anim_dance3"), (6.0, "anim_dance4")]
DIR = "C:/UE/BeatBreaker/Asset_Test/Saved/Captures/light/"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
state = {"t": 0.0, "i": 0, "h": None}
for f in FLAGS:
    story.set_flag(f)
def tick(dt):
    state["t"] += dt
    if state["i"] < len(SHOTS) and state["t"] >= SHOTS[state["i"]][0]:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1600x900 filename=" + DIR + SHOTS[state["i"]][1] + ".png")
        state["i"] += 1
    if state["i"] >= len(SHOTS):
        unreal.unregister_slate_post_tick_callback(state["h"])
state["h"] = unreal.register_slate_post_tick_callback(tick)
print("flags set", FLAGS, "shots", [s[1] for s in SHOTS])
# [AI] 끝
