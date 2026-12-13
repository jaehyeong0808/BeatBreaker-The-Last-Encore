import unreal, builtins
# PIE on L_A with the title showing: take N screenshots with UI ("shot showui") every STEP seconds (title motion check).
N, STEP = __N__, __STEP__
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
d = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBTitleDirector)[0]
st = {"t": 0.0, "k": 0}
builtins._bb_tf = st


def tick(dt):
    st["t"] += dt
    if st["t"] >= st["k"] * STEP:
        unreal.SystemLibrary.execute_console_command(w, "shot showui")
        st["k"] += 1
        if st["k"] >= N:
            unreal.unregister_slate_post_tick_callback(st["h"])


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("title state", d.get_state_name(), "frames", N, STEP)
