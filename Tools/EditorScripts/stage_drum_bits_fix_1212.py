# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# (2026-12-12 feedback 7, user screenshot: small things floating around Kane's drum kit on the main stage.)
# The stage equipment layout (BB_02_STAGE_EQUIPMENT_NoKeys_NoDrums: the team's drums / keys already cut out) still holds
# the small feet / bolts and the front trim of the old drum riser (z 144-150): with the riser gone they hang ~31 cm above
# the stage floor. Writes a copy without them (new asset name, the old one is kept) and puts it on the actor.
DRUM_AREA = ((11080, -780, 140), (11470, -250, 152))   # world box: pieces lying entirely inside are removed
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eal = unreal.EditorAssetLibrary
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
MQ = unreal.GeometryScript_MeshQueries
ME = unreal.GeometryScript_MeshEdits

a = A["BB_02_STAGE_EQUIPMENT"]
comp = a.static_mesh_component
src = comp.static_mesh
base = src.get_path_name().split(".")[0]
if "_Bits" in base:      # re-run: start again from the mesh before this script
    base = base.split("_Bits")[0]
    src = unreal.load_asset(base)
T = comp.get_world_transform()
dm = unreal.DynamicMesh()
dm, _ = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
wo = unreal.GeometryScriptWeldEdgesOptions()
wo.set_editor_property("tolerance", 0.05)
dm = unreal.GeometryScript_MeshRepair.weld_mesh_edges(dm, wo)
res = unreal.GeometryScript_MeshDecomposition.split_mesh_by_components(dm, unreal.DynamicMeshPool())
parts = [x for x in res if isinstance(x, (list, unreal.Array))][0] if isinstance(res, tuple) else res
(x0, y0, z0), (x1, y1, z1) = DRUM_AREA
out = unreal.DynamicMesh()
removed = 0
for p in parts:
    bb = MQ.get_mesh_bounding_box(p)
    pts = [T.transform_location(unreal.Vector(x, y, z)) for x in (bb.min.x, bb.max.x) for y in (bb.min.y, bb.max.y) for z in (bb.min.z, bb.max.z)]
    lo = unreal.Vector(min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts))
    hi = unreal.Vector(max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts))
    if lo.x >= x0 and lo.y >= y0 and lo.z >= z0 and hi.x <= x1 and hi.y <= y1 and hi.z <= z1:
        removed += 1
        continue
    ME.append_mesh(out, p, unreal.Transform())
print("pieces", len(parts), "removed", removed, "tris", dm.get_triangle_count(), "->", out.get_triangle_count())
i = 1
while eal.does_asset_exist("%s_Bits%d" % (base, i)):
    i += 1
path = "%s_Bits%d" % (base, i)
opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
for k, v in [("enable_nanite", src.get_editor_property("nanite_settings").enabled), ("enable_collision", True), ("enable_recompute_normals", False), ("enable_recompute_tangents", False)]:
    opts.set_editor_property(k, v)
sm, _o = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(out, path, opts)
sm.set_editor_property("static_materials", src.get_editor_property("static_materials"))
bs, sbs = sm.get_editor_property("body_setup"), src.get_editor_property("body_setup")
if bs and sbs:
    bs.set_editor_property("collision_trace_flag", sbs.get_editor_property("collision_trace_flag"))
eal.save_loaded_asset(sm)
comp.set_static_mesh(sm)
les.save_current_level()
print("BB_02_STAGE_EQUIPMENT ->", sm.get_name())
# [AI] 끝
