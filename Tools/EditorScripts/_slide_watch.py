# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE monitor (38장): measures how fast opponent / partner move over the floor and which anim plays, and
# counts "slide" time (moving > 60 cm/s while not in a walk/run anim, or faster than the walk can cover).
# CMD: start | stat | stop ; LABEL = fight label.
CMD = "__CMD__"
LABEL = "__LABEL__"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
SW = getattr(builtins, "_bb_sw", None)

if CMD == "start":
    if SW and SW.get("h"):
        unreal.unregister_slate_post_tick_callback(SW["h"])
    fight = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight) if a.get_actor_label() == LABEL][0]
    sw = {"t": 0.0, "f": fight, "last": {}, "vel": {}, "slide": {}, "by": {}, "log": [], "fast": {}}

    def swtick(dt):
        try:
            sw["t"] += dt
            fi = sw["f"]
            if fi.get_state_name() != "Fight" or dt <= 0:
                return
            who = [("opp", fi.get_editor_property("opponent"))]
            try:
                who.append(("partner", fi.get_editor_property("partner")))
            except Exception:
                pass
            for tag, a in who:
                if not a:
                    continue
                m = a.get_component_by_class(unreal.SkeletalMeshComponent)
                hp = m.get_socket_location("Hips")
                p = unreal.Vector(hp.x, hp.y, 0)
                lp = sw["last"].get(tag)
                sw["last"][tag] = p
                if lp is None:
                    continue
                d = (p - lp).length()
                if d > 120:
                    continue
                v = sw["vel"].get(tag, 0.0) * 0.8 + (d / dt) * 0.2
                sw["vel"][tag] = v
                inst = m.get_anim_instance()
                an = "?"
                try:
                    an = inst.get_animation_asset().get_name()
                except Exception:
                    pass
                walking = "Walk" in an or "Jog" in an or "Run" in an
                if v > 60 and not walking:
                    k = tag + ":" + an
                    sw["slide"][k] = sw["slide"].get(k, 0.0) + dt
                if walking and v > 280:
                    k = tag + ":" + an
                    sw["fast"][k] = max(sw["fast"].get(k, 0.0), v)
        except Exception as e:
            if len(sw["log"]) < 30:
                sw["log"].append("ERR " + str(e))

    sw["h"] = unreal.register_slate_post_tick_callback(swtick)
    builtins._bb_sw = sw
    print("slide watch on", LABEL)
elif CMD == "stat":
    print("SW t=%.1f" % SW["t"])
    print("slide seconds (moving >60cm/s without walk):", {k: round(v, 2) for k, v in sorted(SW["slide"].items(), key=lambda x: -x[1])})
    print("walk faster than 280cm/s (max):", {k: round(v) for k, v in SW["fast"].items()})
    print("\n".join(SW["log"]))
elif CMD == "stop":
    if SW and SW.get("h"):
        unreal.unregister_slate_post_tick_callback(SW["h"])
        SW["h"] = None
    print("slide watch off")
# [AI] 끝
