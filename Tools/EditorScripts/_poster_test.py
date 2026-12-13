# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE on L_A (title skipped): stand at the poster, press F, screenshot (with UI) at TIMES, log shot / hidden state.
TIMES = (0.05, 0.45, 0.9, 1.6, 4.0, 6.0, 8.5, 9.6)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
pawn.set_actor_location_and_rotation(unreal.Vector(4470, -640, 150), unreal.Rotator(0, 0, 0), False, True)
pc.set_control_rotation(unreal.Rotator(-8, 0, 0))
st = {"t": -0.6, "k": 0, "pressed": False, "log": []}
builtins._bb_poster = st


def tick(dt):
    st["t"] += dt
    if st["t"] >= 0 and not st["pressed"]:
        st["pressed"] = True
        st["log"].append("prompt before F: '%s'" % story.get_current_prompt())
        story.press_interact()
    if st["k"] < len(TIMES) and st["t"] >= TIMES[st["k"]]:
        unreal.SystemLibrary.execute_console_command(w, "shot showui")
        vt = pc.get_view_target()
        st["log"].append("t%.2f view %s shot %s hidden %s line '%s'" % (st["t"], vt.get_actor_label() if vt else None, story.is_shot_active(), pawn.get_editor_property("hidden"), story.get_current_line_text()[:30]))
        st["k"] += 1
        if st["k"] >= len(TIMES):
            unreal.unregister_slate_post_tick_callback(st["h"])


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("poster test armed")
# [AI] 끝
