# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins, math
# Real key path: Enhanced Input console "Input.+key KEY" / "Input.-key KEY" (goes through IMC_Default -> IA_Move
# -> the character's Move binding), held for SECS seconds; logs control/actor/velocity yaw.  CMD: start | stat.
CMD = "__CMD__"
KEY = "__KEY__"
SECS = __SECS__
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if CMD == "start":
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    pawn = pc.get_controlled_pawn()
    st = {"t": 0.0, "log": [], "last": None, "up": False}
    ai = pawn.get_editor_property("mesh").get_anim_instance()

    def ai_dir():
        for p in ("direction", "Direction"):
            try:
                return "%.0f" % ai.get_editor_property(p)
            except Exception:
                pass
        return "?"
    builtins._bb_key = st
    unreal.SystemLibrary.execute_console_command(w, "Input.+key " + KEY)

    def tick(dt):
        try:
            st["t"] += dt
            if st["t"] >= SECS and not st["up"]:
                st["up"] = True
                unreal.SystemLibrary.execute_console_command(w, "Input.-key " + KEY)
            if st["last"] is None or st["t"] - st["last"] >= (0.03 if st["t"] < 0.6 else 0.1):
                st["last"] = st["t"]
                v = pawn.get_velocity()
                l = pawn.get_actor_location()
                vy = math.degrees(math.atan2(v.y, v.x)) if v.length() > 5 else 0
                st["log"].append("t%.1f pos(%.0f,%.0f) ctrl%.1f act%.1f vel%.1f spd%.0f dir%s" % (
                    st["t"], l.x, l.y, pc.get_control_rotation().yaw, pawn.get_actor_rotation().yaw, vy, v.length(), ai_dir()))
            if st["t"] > SECS + 0.5:
                unreal.unregister_slate_post_tick_callback(st["h"])
        except Exception as e:
            if len(st["log"]) < 40:
                st["log"].append("ERR " + str(e))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    print("key probe", KEY)
else:
    print("\n".join(builtins._bb_key["log"]))
# [AI] 끝
