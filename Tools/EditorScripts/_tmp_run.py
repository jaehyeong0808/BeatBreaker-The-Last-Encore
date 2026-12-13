# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, time, builtins
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
gate = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBStoryGate) if a.get_actor_label() == "Gate_SpineAux"][0]
gate.set_editor_property("move_time", 3.0)
st = {"t0": time.time(), "shots": [0.1, 0.9, 1.6, 2.3, 3.4], "set": False}
builtins._bb_door = st
def tick(dt):
    t = time.time() - st["t0"]
    if not st["set"] and t > 0.15:
        story.set_flag("records_heard"); st["set"] = True
    if st["shots"] and t >= st["shots"][0]:
        st["shots"].pop(0); pc = unreal.GameplayStatics.get_player_controller(w, 0); unreal.SystemLibrary.execute_console_command(w, "shot")
    if not st["shots"]:
        unreal.unregister_slate_post_tick_callback(st["h"])
        open(unreal.Paths.project_saved_dir() + "door_log.txt", "w").write("ok")
st["h"] = unreal.register_slate_post_tick_callback(tick)
# [AI] 끝
