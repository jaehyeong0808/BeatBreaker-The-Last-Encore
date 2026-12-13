# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins, math
# PIE probe for the "player walks in an arc" report: holds a W-like input (camera-forward, like DoMove)
# for SECS seconds from a start spot and logs control yaw / actor yaw / velocity yaw, so any code that
# turns the camera or adds its own movement shows up.  CMD: start | stat.  START = (x, y, z, yaw) or None.
CMD = "__CMD__"
START = __START__
SECS = __SECS__
RIGHT = __RIGHT__
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
if CMD == "start":
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    pawn = pc.get_controlled_pawn()
    TUNE = __TUNE__
    if TUNE:
        mv = pawn.get_editor_property("character_movement")
        mv.set_editor_property("max_acceleration", TUNE[0])
        mv.set_editor_property("ground_friction", TUNE[1])
        mv.set_editor_property("rotation_rate", unreal.Rotator(0, 0, TUNE[2]))
        mv.set_editor_property("braking_deceleration_walking", TUNE[3])
    if START:
        pawn.set_actor_location_and_rotation(unreal.Vector(START[0], START[1], START[2]), unreal.Rotator(0, 0, START[3]), False, True)
        pc.set_control_rotation(unreal.Rotator(0, -10, START[3]))
    st = {"t": 0.0, "log": [], "last": None}
    builtins._bb_move = st

    def tick(dt):
        try:
            body(dt)
        except Exception as e:
            if len(st["log"]) < 3:
                st["log"].append("ERR " + str(e))

    def body(dt):
        st["t"] += dt
        cr = pc.get_control_rotation()
        yaw = cr.yaw
        fwd = unreal.Vector(math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0)
        rgt = unreal.Vector(-fwd.y, fwd.x, 0)
        if st["t"] < SECS:
            # RIGHT != 0: W for the first second, then only D (RIGHT>0) or A (RIGHT<0) - a direction change.
            if RIGHT and st["t"] >= 1.0:
                pawn.add_movement_input(rgt, RIGHT, False)
            else:
                pawn.add_movement_input(fwd, 1.0, False)
        v = pawn.get_velocity()
        l = pawn.get_actor_location()
        if st["last"] is None or st["t"] - st["last"] >= (0.05 if RIGHT and 0.9 < st["t"] < 1.8 else 0.2):
            st["last"] = st["t"]
            vy = math.degrees(math.atan2(v.y, v.x)) if v.length() > 5 else 0
            st["log"].append("t%.1f pos(%.0f,%.0f,%.0f) ctrl%.1f act%.1f vel%.1f spd%.0f" % (st["t"], l.x, l.y, l.z, yaw, pawn.get_actor_rotation().yaw, vy, v.length()))
        if st["t"] > SECS + 0.6:
            unreal.unregister_slate_post_tick_callback(st["h"])

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    print("MOVE probe started", pawn.get_actor_location())
else:
    st = builtins._bb_move
    print("\n".join(st["log"]))
# [AI] 끝
