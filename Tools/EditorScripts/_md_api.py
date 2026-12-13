import unreal
sm = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_02___Fittings_and_signage_001")
print([m for m in dir(sm) if "description" in m.lower() or "commit" in m.lower() or "build" in m.lower()])
md = sm.get_static_mesh_description(0)
print([m for m in dir(md) if any(k in m.lower() for k in ("delete", "triangle_vert", "vertex_position", "get_triangle", "compact", "polygon_triangles"))])