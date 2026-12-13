# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE: does the animation drive Kane/Eve's arm bone lengths (Leon proportions) instead of their own mesh?
# Compares each stand-in's ref-pose bone lengths with the animated distances.
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
acts = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SkeletalMeshActor)}
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
comps = [("Leon(pawn)", pawn.mesh)]
for n in ("Kane_StandIn", "Eve_StandIn"):
    if n in acts:
        comps.append((n, acts[n].skeletal_mesh_component))
for label, sk in comps:
    names = [str(sk.get_bone_name(i)) for i in range(sk.get_num_bones())]
    pref = "mixamorig:" if any(x.startswith("mixamorig:") for x in names) else ""
    out = []
    for parent, child in (("RightShoulder", "RightArm"), ("RightArm", "RightForeArm"), ("RightForeArm", "RightHand"), ("Spine2", "Neck"), ("RightUpLeg", "RightLeg")):
        c = pref + child
        if c not in names:
            out.append("%s?" % child)
            continue
        ref = sk.get_ref_pose_position(names.index(c)).length()
        anim = (sk.get_socket_location(c) - sk.get_socket_location(pref + parent)).length() / max(sk.get_world_scale().x, 1e-3)
        out.append("%s ref %.1f anim %.1f" % (child, ref, anim))
    try:
        toe = min(sk.get_socket_location(pref + "LeftToeBase").z, sk.get_socket_location(pref + "RightToeBase").z)
        hit = unreal.SystemLibrary.line_trace_single(w, sk.get_socket_location(pref + "Hips"), sk.get_socket_location(pref + "Hips") - unreal.Vector(0, 0, 300),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [sk.get_owner()], unreal.DrawDebugTrace.NONE, True)
        floor = hit.to_tuple()[4].z if hit else float("nan")
        out.append("toe-floor %.1f" % (toe - floor))
    except Exception as e:
        out.append("toe ? %s" % e)
    print("ARMLEN", label, str(sk.skeletal_mesh_asset.get_name()) if sk.skeletal_mesh_asset else None, " | ".join(out))
# [AI] 끝
