# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# Editor (no PIE): move the level viewport to each (from, look_at) and take "HighResShot 960x540".
VIEWS = [
    ((12093, -2150, 420), (12093, -2600, 180)),
    ((12093, -2780, 420), (12093, -2350, 180)),
    ((12420, -2461, 420), (11950, -2461, 180)),
    ((11760, -2461, 420), (12200, -2461, 180)),
    ((11650, -1368, 380), (12359, -1368, 330)),
    ((13700, 481, 420), (13013, 481, 400)),]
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
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 960x540")
        st["shot"] = True
        st["t"] = 0.0


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("views", len(VIEWS))
# [AI] 끝
