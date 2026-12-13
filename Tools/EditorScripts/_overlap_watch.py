# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE monitor (37장): every frame, checks whether the fight opponent / partner body (capsule 30 x 70 at hips height,
# lifted off the floor) overlaps a static prop. Logs the prop names. CMD: start | stat | stop ; LABEL = fight label.
CMD = "__CMD__"
LABEL = "__LABEL__"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
OW = getattr(builtins, "_bb_ovw", None)

if CMD == "start":
    if OW and OW.get("h"):
        unreal.unregister_slate_post_tick_callback(OW["h"])
    fight = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight) if a.get_actor_label() == LABEL][0]
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    ow = {"t": 0.0, "hits": {}, "frames": 0, "bad": 0, "f": fight, "log": []}

    def ovtick(dt):
        try:
            ow["t"] += dt
            fi = ow["f"]
            if fi.get_state_name() != "Fight":
                return
            ow["frames"] += 1
            who = [("opp", fi.get_editor_property("opponent"))]
            try:
                pa = fi.get_editor_property("partner")
                if pa:
                    who.append(("partner", pa))
            except Exception:
                pass
            ign = [fi, pawn] + [a for _, a in who if a]
            for tag, a in who:
                if not a:
                    continue
                m = a.get_component_by_class(unreal.SkeletalMeshComponent)
                hp = m.get_socket_location("Hips")
                c = unreal.Vector(hp.x, hp.y, 117 + 105)
                res = unreal.SystemLibrary.capsule_overlap_actors(w, c, 26.0, 70.0, [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1], None, ign)
                acts = res[1] if isinstance(res, tuple) else (res or [])
                acts = [x for x in (acts or []) if x.get_actor_label() not in ("BB_00_ARCHITECTURE",)]
                if acts:
                    ow["bad"] += 1
                    for x in acts:
                        k = tag + ":" + x.get_actor_label()
                        if k not in ow["hits"]:
                            ow["log"].append("%.2f %s inside %s at (%.0f,%.0f)" % (ow["t"], tag, x.get_actor_label(), c.x, c.y))
                        ow["hits"][k] = ow["hits"].get(k, 0) + 1
        except Exception as e:
            if len(ow["log"]) < 50:
                ow["log"].append("ERR " + str(e))

    ow["h"] = unreal.register_slate_post_tick_callback(ovtick)
    builtins._bb_ovw = ow
    print("overlap watch on", LABEL)
elif CMD == "stat":
    print("OVW t=%.1f fightframes=%d badframes=%d" % (OW["t"], OW["frames"], OW["bad"]))
    print(OW["hits"])
    print("\n".join(OW["log"][-30:]))
elif CMD == "stop":
    if OW and OW.get("h"):
        unreal.unregister_slate_post_tick_callback(OW["h"])
        OW["h"] = None
    print("overlap watch off")
# [AI] 끝
