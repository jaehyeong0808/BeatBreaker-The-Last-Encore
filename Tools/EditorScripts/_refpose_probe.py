# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Editor world: spawn each character mesh in ref pose (no anim) and compare toe bone height with the mesh bottom.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for path in ["/Game/BeatBreaker/Characters/Leon/leon", "/Game/BeatBreaker/Characters/Kane/kane", "/Game/BeatBreaker/Characters/Eve/eve"]:
    m = unreal.load_asset(path)
    a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, -5000), unreal.Rotator(0, 0, 0))
    sk = a.skeletal_mesh_component
    sk.set_skinned_asset_and_update(m)
    b = m.get_bounds()
    zmin = b.origin.z - b.box_extent.z
    zmax = b.origin.z + b.box_extent.z
    out = []
    for n in ["Hips", "LeftUpLeg", "LeftFoot", "LeftToeBase", "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand", "Spine2", "Neck"]:
        p = sk.get_socket_location(n) - unreal.Vector(0, 0, -5000)
        out.append("%s(%.1f,%.1f,%.1f)" % (n, p.x, p.y, p.z))
    print(path.split("/")[-1], "bounds z %.1f..%.1f" % (zmin, zmax), " ".join(out))
    eas.destroy_actor(a)
# [AI] 끝
