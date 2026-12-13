# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE: teleport the player to POS (x,y,z,yaw), hold KEY (Enhanced Input), take N "shot showui" frames every STEP s
# starting at T0 (visual check of a locomotion direction). Frames -> Saved\Screenshots\WindowsEditor.
KEY, POS, N, STEP, T0 = "__KEY__", (__POS__), __N__, __STEP__, __T0__
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
pawn.set_actor_location_and_rotation(unreal.Vector(POS[0], POS[1], POS[2]), unreal.Rotator(0, 0, POS[3]), False, True)
pc.set_control_rotation(unreal.Rotator(-10, POS[3], 0))
st = {"t": 0.0, "k": 0, "up": False}
builtins._bb_kf = st
unreal.SystemLibrary.execute_console_command(w, "Input.+key " + KEY)


def tick(dt):
    st["t"] += dt
    if st["k"] < N and st["t"] >= T0 + st["k"] * STEP:
        unreal.SystemLibrary.execute_console_command(w, "shot showui")
        st["k"] += 1
    if st["k"] >= N and not st["up"]:
        st["up"] = True
        unreal.SystemLibrary.execute_console_command(w, "Input.-key " + KEY)
        unreal.unregister_slate_post_tick_callback(st["h"])


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("key frames", KEY, POS)
# [AI] 끝
