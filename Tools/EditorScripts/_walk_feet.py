# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins, math
# Walk probe: idle 1 s, then DoMove(MOVE) for SECS s. Per tick: lowest foot point above the floor (feet/toes),
# and where the mesh's root/pelvis is relative to the capsule (does the body drift or turn away from the capsule?).
CMD = "__CMD__"
MOVE = __MOVE__
SECS = __SECS__
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if CMD == "start":
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    pawn = pc.get_controlled_pawn()
    sk = pawn.get_editor_property("mesh")
    names = [str(n) for n in sk.get_all_socket_names()]
    feet = [n for n in names if n.lower().endswith(("leftfoot", "rightfoot", "lefttoebase", "righttoebase", "lefttoe_end", "righttoe_end"))]
    hips = [n for n in names if n.lower().endswith("hips")][:1]
    st = {"t": 0.0, "log": ["feet " + ",".join(feet) + " hips " + ",".join(hips)], "last": None, "rows": []}
    builtins._bb_wf = st

    def tick(dt):
        try:
            st["t"] += dt
            moving = 1.0 <= st["t"] < 1.0 + SECS
            if moving:
                cy = math.radians(pc.get_control_rotation().yaw)
                f = unreal.Vector(math.cos(cy), math.sin(cy), 0)
                r = unreal.Vector(-math.sin(cy), math.cos(cy), 0)
                pawn.add_movement_input(f, MOVE[1], True)
                pawn.add_movement_input(r, MOVE[0], True)
            loc = pawn.get_actor_location()
            hit = unreal.SystemLibrary.line_trace_single(w, loc, loc - unreal.Vector(0, 0, 300), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                         False, [pawn], unreal.DrawDebugTrace.NONE, True)
            floor = hit.to_tuple()[4].z if hit else loc.z - 92
            zs = {n: sk.get_socket_location(n).z - floor for n in feet}
            low = min(zs.values()) if zs else 0
            hp = sk.get_socket_location(hips[0]) if hips else loc
            yaw = math.radians(pawn.get_actor_rotation().yaw)
            dx, dy = hp.x - loc.x, hp.y - loc.y
            fwd = dx * math.cos(yaw) + dy * math.sin(yaw)
            side = -dx * math.sin(yaw) + dy * math.cos(yaw)
            st["rows"].append((st["t"], moving, low, fwd, side, hp.z - floor))
            # planted-foot slide: horizontal speed of the lower ToeBase while it is near its lowest
            tb = {k: sk.get_socket_location(k) for k in ("LeftToeBase", "RightToeBase")}
            prev = st.get("prevtb")
            if prev and dt > 0 and moving and st["t"] > 1.5:
                lowk = min(tb, key=lambda k: tb[k].z)
                d = tb[lowk] - prev[lowk]
                st.setdefault("slide", []).append(((d.x ** 2 + d.y ** 2) ** 0.5 / dt, tb[lowk].z - floor))
            st["prevtb"] = tb
            if st["last"] is None or st["t"] - st["last"] >= (0.04 if 0.95 < st["t"] < 1.6 else 0.1):
                st["last"] = st["t"]
                v = pawn.get_velocity()
                st["log"].append("t%.2f %s spd%3.0f lowfoot %5.1f  L %5.1f R %5.1f  hips fwd %5.1f side %5.1f up %5.1f  act%.0f hipsW(%.0f,%.0f) dir-ish" % (
                    st["t"], "MOVE" if moving else "idle", v.length(), low,
                    min([z for n, z in zs.items() if "Left" in n] or [0]), min([z for n, z in zs.items() if "Right" in n] or [0]),
                    fwd, side, hp.z - floor, pawn.get_actor_rotation().yaw, hp.x, hp.y))
            if st["t"] > SECS + 1.6:
                unreal.unregister_slate_post_tick_callback(st["h"])
        except Exception as e:
            if len(st["log"]) < 60:
                st["log"].append("ERR " + str(e))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    print("walk feet probe started")
else:
    st = builtins._bb_wf
    print("\n".join(st["log"][8:40]))
    sl = st.get("slide", [])
    if sl:
        lo = min(z for s, z in sl)
        con = [s for s, z in sl if z < lo + 2.0]
        print("contact frames %d (foot within 2 cm of its lowest %.1f): foot slide speed avg %.0f cm/s max %.0f (body speed ~%s)" % (
            len(con), lo, sum(con) / max(len(con), 1), max(con or [0]), "see log"))
    for tag, cond in (("idle", lambda r: not r[1]), ("move", lambda r: r[1] and r[0] > 1.5)):
        rs = [r for r in st["rows"] if cond(r)]
        if rs:
            print("%s: lowest-foot min %.1f avg %.1f max %.1f | hips fwd avg %.1f side avg %.1f up avg %.1f (n=%d)" % (
                tag, min(r[2] for r in rs), sum(r[2] for r in rs) / len(rs), max(r[2] for r in rs),
                sum(r[3] for r in rs) / len(rs), sum(r[4] for r in rs) / len(rs), sum(r[5] for r in rs) / len(rs), len(rs)))
# [AI] 끝
