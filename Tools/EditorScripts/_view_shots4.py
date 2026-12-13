import unreal, builtins
# Editor (no PIE): move the level viewport to each (from, look_at) and take "HighResShot 1280x720".
VIEWS = [
    ((3050, 1450, 220), (4100, 2250, 80)),
    ((3700, 1450, 900), (4000, 2200, 0)),]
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