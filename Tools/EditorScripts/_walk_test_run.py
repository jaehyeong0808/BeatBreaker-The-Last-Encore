# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Test (PIE): teleport the player, then walk through waypoints with movement input (optional jumps),
# logging the position every 0.5 s, to check that nothing traps the capsule.
# ROUTE = [(x, y, jump?), ...]; START = (x, y, z, yaw); TIMEOUT seconds.
# Everything lives inside run() so the tick callback keeps its own state (remote exec shares globals between runs).


def run(START, ROUTE, TIMEOUT):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    pawn = pc.get_controlled_pawn()
    pawn.set_actor_location_and_rotation(unreal.Vector(START[0], START[1], START[2]), unreal.Rotator(0, 0, START[3]), False, True)
    st = {"t": 0.0, "i": 0, "log": 0.0, "h": None, "jumped": -1, "done": False}

    def tick(dt):
        if st["done"]:
            return
        st["t"] += dt
        try:
            l = pawn.get_actor_location()
        except Exception:
            st["done"] = True
            return
        if st["i"] < len(ROUTE):
            tx, ty, jump = ROUTE[st["i"]]
            d = unreal.Vector(tx - l.x, ty - l.y, 0)
            if d.length() < 45:
                unreal.log("WALK reached wp%d at t=%.1f (%.0f,%.0f,%.0f)" % (st["i"], st["t"], l.x, l.y, l.z))
                st["i"] += 1
            else:
                dn = d.normal()
                pawn.add_movement_input(dn, 1.0, False)
                pc.set_control_rotation(unreal.Rotator(0, -10, unreal.MathLibrary.deg_atan2(dn.y, dn.x)))
                if jump and st["jumped"] != st["i"] and d.length() < 260:
                    pawn.jump()
                    st["jumped"] = st["i"]
                    unreal.log("WALK jump at (%.0f,%.0f,%.0f)" % (l.x, l.y, l.z))
        if st["t"] - st["log"] >= 0.5:
            st["log"] = st["t"]
            unreal.log("WALK t=%.1f wp=%d pos (%.0f,%.0f,%.0f)" % (st["t"], st["i"], l.x, l.y, l.z))
        if st["i"] >= len(ROUTE) or st["t"] > TIMEOUT:
            unreal.log("WALK END %s t=%.1f (%.0f,%.0f,%.0f)" % ("OK" if st["i"] >= len(ROUTE) else "STUCK/TIMEOUT wp%d" % st["i"], st["t"], l.x, l.y, l.z))
            st["done"] = True
            unreal.unregister_slate_post_tick_callback(st["h"])

    st["h"] = unreal.register_slate_post_tick_callback(tick)


run((7050,0,130,0), [(7800,0,False)], 3)
# [AI] 끝
