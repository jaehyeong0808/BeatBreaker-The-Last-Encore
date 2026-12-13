# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# List actors near Eve's stand-in (to find her keyboard / piano) in the open map.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eve = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "Eve_StandIn"][0]
E = eve.get_actor_location()
print("eve", E, eve.get_actor_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    L = a.get_actor_location()
    d = ((L.x - E.x) ** 2 + (L.y - E.y) ** 2) ** 0.5
    if d < 700 and a != eve:
        o, e = a.get_actor_bounds(False)
        meshes = []
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            if m:
                meshes.append(m.get_name())
        for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
            m = c.get_editor_property("skeletal_mesh_asset") if hasattr(c, "skeletal_mesh_asset") else None
            meshes.append("SK:" + (m.get_name() if m else "?"))
        print("%-34s %-22s d%5.0f loc(%.0f,%.0f,%.0f) yaw %.0f scale %s ext(%.0f,%.0f,%.0f) %s" % (
            a.get_actor_label()[:34], a.get_class().get_name()[:22], d, L.x, L.y, L.z, a.get_actor_rotation().yaw,
            a.get_actor_scale3d(), e.x, e.y, e.z, meshes[:3]))
# [AI] 끝
