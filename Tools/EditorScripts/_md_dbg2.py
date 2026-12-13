import unreal
sm = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_02___Fittings_and_signage_001")
md = sm.get_static_mesh_description(0)
out = []
vi = md.get_triangle_vertex_instances(unreal.TriangleID(0))
out.append("vi %s" % [v.id_value for v in vi])
out.append(str([m for m in dir(md) if "vertex_instance" in m]))
try:
    out.append("vtx %s" % [md.get_vertex_instance_vertex(v).id_value for v in vi])
except Exception as e:
    out.append("ERR %s" % e)
print("\n".join(out))