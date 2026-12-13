# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Lists actors near (X,Y) with their mesh assets (static / skeletal) -> Saved\near_mesh.txt
X, Y, R = 11950.0, -2380.0, 450.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out = []
for a in eas.get_all_level_actors():
    l = a.get_actor_location()
    if abs(l.x - X) > R or abs(l.y - Y) > R:
        continue
    meshes = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if c.static_mesh:
            meshes.append(c.static_mesh.get_path_name().split(".")[-1])
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        m = c.get_skeletal_mesh_asset()
        if m:
            meshes.append("SK:" + m.get_path_name())
    out.append("%-34s %-22s (%6.0f,%6.0f,%5.0f) yaw %4.0f %s %s" % (a.get_actor_label()[:34], a.get_class().get_name()[:22], l.x, l.y, l.z,
                                                               a.get_actor_rotation().yaw, a.get_folder_path(), ",".join(meshes[:4])))
open(unreal.Paths.project_saved_dir() + "near_mesh.txt", "w", encoding="utf-8").write("\n".join(out))
print("NEAR", len(out))
# [AI] 끝
