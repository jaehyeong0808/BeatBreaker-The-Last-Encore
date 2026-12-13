# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE (L_A): skips the title, then turns the camera slowly (look progress fills from control-rotation change) and
# takes UI screenshots of the bottom-left controls guide. WASD can't be faked from Python, so the move bar only
# shows "걸어 보기" here; logs GUIDE ...
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for d in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBTitleDirector):
    d.skip_to_play()
st = {"t": 0.0, "h": None, "shots": set()}


def shot(tag):
    if tag in st["shots"]:
        return
    st["shots"].add(tag)
    unreal.SystemLibrary.execute_console_command(w, "Shot showui")
    unreal.log("GUIDE shot %s t=%.1f" % (tag, st["t"]))


def tick(dt):
    st["t"] += dt
    t = st["t"]
    try:
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        if 4.0 < t < 9.0:
            r = pc.get_control_rotation()
            pc.set_control_rotation(unreal.Rotator(r.roll, r.pitch, r.yaw + 30.0 * dt))
        if t > 3.5:
            shot("start")
        if t > 6.5:
            shot("half_look")
        if t > 10.5:
            shot("look_done")
        if t > 11.0:
            f = [a.get_actor_label() for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBControlsGuide)]
            unreal.log("GUIDE end guides=%s" % f)
            unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception as ex:
        unreal.log("GUIDE error %s" % ex)
        unreal.unregister_slate_post_tick_callback(st["h"])


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("GUIDE armed")
# [AI] 끝
