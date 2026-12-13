# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE: how far above the floor are the feet of Leon / Kane / Eve? (floating report 2026-12-04)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
targets = [("Leon", pawn)]
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    lab = a.get_actor_label()
    if lab in ("Kane_StandIn", "Eve_StandIn"):
        targets.append((lab, a))
for name, a in targets:
    sk = a.get_component_by_class(unreal.SkeletalMeshComponent)
    names = [str(n) for n in sk.get_all_socket_names()]
    feet = [n for n in names if n.lower().endswith(("leftfoot", "rightfoot", "lefttoebase", "righttoebase", "lefttoe_end", "righttoe_end"))]
    loc = a.get_actor_location()
    hit = unreal.SystemLibrary.line_trace_single(w, loc + unreal.Vector(0, 0, 50), loc - unreal.Vector(0, 0, 400),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [a], unreal.DrawDebugTrace.NONE, True)
    floor = None
    if hit:
        t = hit.to_tuple()
        floor = t[4].z
    b = sk.get_editor_property("bounds") if False else None
    o, e, r = unreal.SystemLibrary.get_actor_bounds(a, True) if False else (None, None, None)
    comp_loc = sk.get_world_location()
    print("==", name, "actor z %.1f comp z %.1f floor %s scale %s" % (loc.z, comp_loc.z, ("%.1f" % floor) if floor is not None else None, sk.get_world_scale()))
    for n in feet:
        p = sk.get_socket_location(n)
        print("   %-28s z %.1f  above floor %s" % (n, p.z, ("%.1f" % (p.z - floor)) if floor is not None else "?"))
    if hasattr(a, "get_capsule_component"):
        cap = a.get_capsule_component()
        print("   capsule half height", cap.get_scaled_capsule_half_height(), "mesh rel", sk.get_editor_property("relative_location"))
    print("   bones", len(names), names[:6])
# [AI] 끝
