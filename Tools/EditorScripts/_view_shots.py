# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# Editor (no PIE): move the level viewport to each (from, look_at) and take "HighResShot 960x540".
VIEWS = [
    ((6790, 430, 200), (6790, 778, 175)),
    ((12060, -1368, 330), (12359, -1368, 322)),
    ((12093, -2461, 330), (12493, -2461, 250)),
    ((12093, -2461, 330), (11693, -2461, 250)),
    ((12093, -2461, 330), (12093, -2061, 250)),
    ((12093, -2461, 330), (12093, -2861, 250)),
    ((12871, -1200, 360), (12940, -850, 340)),
    ((13380, 481, 400), (13013, 481, 380)),
    ((12560, 364, 380), (12264, 364, 280)),
]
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
