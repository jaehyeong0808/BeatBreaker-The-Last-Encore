import unreal
# Actors whose bounds contain point P (to find what the practice-robot geometry belongs to) -> Saved\contains.txt
P = unreal.Vector(11891, -2318, 200)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out = []
for a in eas.get_all_level_actors():
    o, e = a.get_actor_bounds(False)
    if abs(P.x - o.x) <= e.x and abs(P.y - o.y) <= e.y and abs(P.z - o.z) <= e.z:
        meshes = [c.static_mesh.get_path_name() for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]
        out.append("%-40s %-20s o(%6.0f,%6.0f,%5.0f) e(%5.0f,%5.0f,%5.0f) %s" % (a.get_actor_label()[:40], a.get_class().get_name()[:20], o.x, o.y, o.z, e.x, e.y, e.z, meshes[:2]))
open(unreal.Paths.project_saved_dir() + "contains.txt", "w", encoding="utf-8").write("\n".join(out))
print("CONTAINS", len(out))
