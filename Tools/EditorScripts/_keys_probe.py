# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Probe: which triangles of the merged Blender meshes make up Eve's keyboard (and its stand).
# Prints actor transforms and the world bounds of the connected pieces found in a seed box.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
SEED_MIN = unreal.Vector(*__MIN__)
SEED_MAX = unreal.Vector(*__MAX__)
GS = unreal
for lab in ["BB_11_INSTRUMENT_DETAILS", "BB_02_STAGE_EQUIPMENT"]:
    a = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if x.get_actor_label() == lab][0]
    comp = a.static_mesh_component
    sm = comp.get_editor_property("static_mesh")
    T = comp.get_world_transform()
    print("==", lab, sm.get_path_name(), "loc", T.translation, "rot", T.rotation.rotator(), "scale", T.scale3d,
          "nanite", sm.get_editor_property("nanite_settings").enabled)
    dm = unreal.DynamicMesh()
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD()
    dm, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, opts, lod)
    print("  copy", outcome, "tris", dm.get_triangle_count() if hasattr(dm, "get_triangle_count") else "?")
    inv = T.inverse()
    lo = inv.transform_location(SEED_MIN)
    hi = inv.transform_location(SEED_MAX)
    box = unreal.Box(unreal.Vector(min(lo.x, hi.x), min(lo.y, hi.y), min(lo.z, hi.z)), unreal.Vector(max(lo.x, hi.x), max(lo.y, hi.y), max(lo.z, hi.z)))
    dm, sel = unreal.GeometryScript_MeshSelection.select_mesh_elements_in_box(dm, box, unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 3)
    dm, b0, e0 = unreal.GeometryScript_MeshSelectionQueries.get_mesh_selection_bounding_box(dm, sel)
    dm, sel2 = unreal.GeometryScript_MeshSelection.expand_mesh_selection_to_connected(dm, sel)
    dm, b1, e1 = unreal.GeometryScript_MeshSelectionQueries.get_mesh_selection_bounding_box(dm, sel2)
    def wb(b):
        p0 = T.transform_location(b.min)
        p1 = T.transform_location(b.max)
        return "(%.0f..%.0f, %.0f..%.0f, %.0f..%.0f)" % (min(p0.x, p1.x), max(p0.x, p1.x), min(p0.y, p1.y), max(p0.y, p1.y), min(p0.z, p1.z), max(p0.z, p1.z))
    n0 = unreal.GeometryScript_MeshSelection.get_mesh_selection_info(sel)[1] if hasattr(unreal.GeometryScript_MeshSelection, "get_mesh_selection_info") else "?"
    n1 = unreal.GeometryScript_MeshSelection.get_mesh_selection_info(sel2)[1] if hasattr(unreal.GeometryScript_MeshSelection, "get_mesh_selection_info") else "?"
    print("  seed", n0, "empty", e0, wb(b0))
    print("  connected", n1, "empty", e1, wb(b1))
# [AI] 끝
