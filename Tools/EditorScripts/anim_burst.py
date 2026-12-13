# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# Set story flags and take HighResShots at fixed times afterwards, all inside the game (no remote-call delay).
# Edit FLAGS / SHOTS below (or copy). Shots: (seconds after the flags, file name in Saved/Captures/light).
FLAGS = ["kane_fight_start", "kane_defeated"]
SHOTS = [(0.35, "anim_finisher1"), (0.75, "anim_finisher2"), (1.15, "anim_finisher3"), (1.6, "anim_finisher4")]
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
