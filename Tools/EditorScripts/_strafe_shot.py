import unreal, builtins
# Hold KEY (Enhanced Input console) and take a HighResShot after SHOT_AT seconds (visual check of strafing / feet).
KEY = "__KEY__"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pc.set_control_rotation(unreal.Rotator(0, -14, 0))
st = {"t": 0.0, "shot": False, "up": False}
builtins._bb_ss = st
unreal.SystemLibrary.execute_console_command(w, "Input.+key " + KEY)


def tick(dt):
    st["t"] += dt
    if st["t"] > 0.9 and not st["shot"]:
        st["shot"] = True
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")
    if st["t"] > 1.3 and not st["up"]:
        st["up"] = True
        unreal.SystemLibrary.execute_console_command(w, "Input.-key " + KEY)
        unreal.unregister_slate_post_tick_callback(st["h"])


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("strafe shot", KEY)
