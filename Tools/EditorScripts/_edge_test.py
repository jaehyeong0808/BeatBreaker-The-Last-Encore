# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins, math
# Finale stage edge test: start Fight_Final, push Leon toward the audience (-X) by walking and dashing for SECS,
# log his position and whether there is floor under him. CMD: start | stat.
CMD = "__CMD__"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def lab(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_actor_label() == label:
            return a


if CMD == "start":
    f = lab("Fight_Final")
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    st = {"t": 0.0, "log": [], "last": -1, "minx": 1e9, "f": f, "pawn": pawn, "dash": 0.0}
    builtins._bb_edge = st
    f.start_fight()
    f.skip_intro()

    def tick(dt):
        try:
            st["t"] += dt
            s = f.get_state_name()
            if s != "Fight":
                return
            DIR = __DIR__
            pawn.add_movement_input(unreal.Vector(DIR[0], DIR[1], 0), 1.0, True)
            if st["t"] - st["dash"] > 0.7:
                st["dash"] = st["t"]
                f.press_dodge()
            l = pawn.get_actor_location()
            st["minx"] = min(st["minx"], l.x)
            hit = unreal.SystemLibrary.line_trace_single(w, l, l - unreal.Vector(0, 0, 200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                         False, [pawn], unreal.DrawDebugTrace.NONE, True)
            fz = hit.to_tuple()[4].z if hit else -999
            if int(st["t"] * 4) != st["last"]:
                st["last"] = int(st["t"] * 4)
                st["log"].append("t%.2f pos(%.0f,%.0f,%.0f) floor %.0f %s" % (st["t"], l.x, l.y, l.z, fz, s))
            if st["t"] > 9.0:
                unreal.unregister_slate_post_tick_callback(st["h"])
        except Exception as e:
            if len(st["log"]) < 50:
                st["log"].append("ERR " + str(e))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    print("edge test started", f.get_state_name())
else:
    st = builtins._bb_edge
    print("\n".join(st["log"][-30:]))
    print("min x %.0f (stage lip ~10519 at the stairs, ~10590 beside them)" % st["minx"])
    st["f"].force_win()
# [AI] 끝
