# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE: cut to each camera in CAMS (labels, comma separated) for 0.6 s and take a "shot showui". Hides the player.
CAMS = [c.strip() for c in "Cam_Inspect_AuxPower,Cam_Inspect_SpineGate".split(",") if c.strip()]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
by = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)}
st = {"t": 0.0, "i": -1, "shot": True}
builtins._bb_cs = st
pawn.set_actor_hidden_in_game(True)


def tick(dt):
    st["t"] += dt
    if st["shot"] and st["t"] > 0.15:
        st["i"] += 1
        st["shot"] = False
        st["t"] = 0.0
        if st["i"] >= len(CAMS):
            pawn.set_actor_hidden_in_game(False)
            pc.set_view_target_with_blend(pawn, 0.0)
            unreal.unregister_slate_post_tick_callback(st["h"])
            return
        cam = by.get(CAMS[st["i"]])
        if cam:
            pc.set_view_target_with_blend(cam, 0.0)
    elif not st["shot"] and st["t"] > 0.6:
        unreal.SystemLibrary.execute_console_command(w, "shot showui")
        st["shot"] = True
        st["t"] = 0.0


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("cam shots", CAMS, "missing", [c for c in CAMS if c not in by])
# [AI] 끝
