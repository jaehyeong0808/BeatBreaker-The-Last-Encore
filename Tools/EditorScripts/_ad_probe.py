# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins, math
# A/D probe through the character's own DoMove (what IA_Move calls), every tick.
# CMD: start | stat.  MOVE = (right, forward) held for SECS seconds.
CMD = "__CMD__"
MOVE = __MOVE__
SECS = __SECS__
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
if CMD == "start":
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    pawn = pc.get_controlled_pawn()
    st = {"t": 0.0, "log": [], "last": None}
    builtins._bb_ad = st
    st["log"].append("pawn %s cls %s ctrlyaw-input %s orient %s" % (pawn.get_name(), pawn.get_class().get_name(),
                     pawn.get_editor_property("use_controller_rotation_yaw"),
                     pawn.get_editor_property("character_movement").get_editor_property("orient_rotation_to_movement")))

    def tick(dt):
        try:
            st["t"] += dt
            if st["t"] < SECS:
                pawn.do_move(MOVE[0], MOVE[1])
            v = pawn.get_velocity()
            l = pawn.get_actor_location()
            if st["last"] is None or st["t"] - st["last"] >= 0.1:
                st["last"] = st["t"]
                cr = pc.get_control_rotation()
                vy = math.degrees(math.atan2(v.y, v.x)) if v.length() > 5 else 0
                cam = pc.player_camera_manager.get_camera_rotation()
                st["log"].append("t%.1f pos(%.0f,%.0f) ctrl%.1f cam%.1f/%.1f act%.1f vel%.1f spd%.0f" % (
                    st["t"], l.x, l.y, cr.yaw, cam.yaw, cam.pitch, pawn.get_actor_rotation().yaw, vy, v.length()))
            if st["t"] > SECS + 0.5:
                unreal.unregister_slate_post_tick_callback(st["h"])
        except Exception as e:
            if len(st["log"]) < 40:
                st["log"].append("ERR " + str(e))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    print("AD probe started", pawn.get_actor_location())
else:
    print("\n".join(builtins._bb_ad["log"]))
# [AI] 끝
