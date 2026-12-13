# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# Editor (no PIE): move the level viewport to each (from, look_at) and take "HighResShot 1280x720".
VIEWS = [
    ((11560, -1830, 360), (11910, -2250, 170)),
    ((12250, -2150, 330), (11880, -2300, 180)),]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
st = {"t": 0.0, "i": -1, "shot": True}
builtins._bb_vs = st


def tick(dt):
    st["t"] += dt
    if st["shot"] and st["t"] > 0.2:
        st["i"] += 1
        st["shot"] = False
        st["t"] = 0.0
        if st["i"] >= len(VIEWS):
            unreal.unregister_slate_post_tick_callback(st["h"])
            return
        f, l = VIEWS[st["i"]]
        f = unreal.Vector(*f)
        ues.set_level_viewport_camera_info(f, unreal.MathLibrary.find_look_at_rotation(f, unreal.Vector(*l)))
    elif not st["shot"] and st["t"] > 1.0:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1280x720")
        st["shot"] = True
        st["t"] = 0.0


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("views", len(VIEWS))
# [AI] 끝
