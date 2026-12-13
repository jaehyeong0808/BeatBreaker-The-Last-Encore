# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE: sole height (imported bounds bottom) vs floor for Leon and the stand-ins.
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
targets = [("Leon", pawn)]
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() in ("Kane_StandIn", "Eve_StandIn"):
        targets.append((a.get_actor_label(), a))
for name, a in targets:
    sk = a.get_component_by_class(unreal.SkeletalMeshComponent)
    mesh = sk.get_editor_property("skeletal_mesh_asset") if hasattr(sk, "get_editor_property") else None
    b = mesh.get_bounds()
    ib = mesh.get_imported_bounds() if hasattr(mesh, "get_imported_bounds") else None
    lo = b.origin.z - b.box_extent.z
    s = sk.get_world_scale().z
    comp = sk.get_world_location().z
    loc = a.get_actor_location()
    hit = unreal.SystemLibrary.line_trace_single(w, loc + unreal.Vector(0, 0, 50), loc - unreal.Vector(0, 0, 400),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [a], unreal.DrawDebugTrace.NONE, True)
    floor = hit.to_tuple()[4].z if hit else None
    print("== %s mesh %s bounds bottom %.2f (x%.2f) imported %s comp z %.2f sole z %.2f floor %s" % (
        name, mesh.get_name(), lo, s, ("%.2f" % (ib.origin.z - ib.box_extent.z)) if ib else "-", comp, comp + lo * s, floor))
    for bn in ("LeftToeBase", "RightToeBase", "LeftFoot"):
        print("   ", bn, "%.2f" % (sk.get_socket_location(bn).z - (floor or 0)))
# [AI] 끝
