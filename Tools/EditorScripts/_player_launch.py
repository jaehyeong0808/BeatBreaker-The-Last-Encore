# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: hold "forward" movement input on the PIE player for ~1.5 s (per-tick callback) and take a HighResShot mid-run
SHOT = "C:/UE/BeatBreaker/Asset_Test/Saved/Captures/light/leon_run3.png"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_character(w, 0)
state = {"t": 0.0, "shot": False, "h": None}
def tick(dt):
    state["t"] += dt
    p.add_movement_input(p.get_actor_forward_vector(), 1.0, True)
    if state["t"] > 0.9 and not state["shot"]:
        state["shot"] = True
        print("speed", round(p.get_velocity().length()), "shot")
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1600x900 filename=" + SHOT)
    if state["t"] > 1.6:
        unreal.unregister_slate_post_tick_callback(state["h"])
state["h"] = unreal.register_slate_post_tick_callback(tick)
print("holding forward")
# [AI] 끝
