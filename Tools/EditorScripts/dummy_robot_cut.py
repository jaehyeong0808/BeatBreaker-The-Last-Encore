# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# 2026-12-06 (31장): cut the static training robot out of the merged layout mesh BB_02___Fittings_and_signage_001
# (L_E). The world-box hole material (dummy_robot_hide.py) hid it from the camera but Nanite + virtual shadow maps
# still drew its shadow, and its collision still pushed the camera. So: delete every polygon of the source mesh whose
# corners are all inside the robot box, build that into a temp mesh (with the same 21 material slots), copy it back
# as LOD0 (set_lod_from_static_mesh keeps the mesh's own build / Nanite settings), original materials back on the slots.
# Notes: get_triangle_vertices() returns garbage in Python -> go through vertex instances. A temp mesh with no
# material slots crashes set_lod_from_static_mesh.
# Backup: Saved\Backup_20261206_dummy_robot\BB_02___Fittings_and_signage_001.uasset (+ L_E_Backstage.umap)
MESH = "/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_02___Fittings_and_signage_001"
BOX_MIN = unreal.Vector(11820, -2413, 110)      # world (robot footprint x 11850..11940, y -2385..-2250, top ~357)
BOX_MAX = unreal.Vector(11970, -2223, 380)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
eal = unreal.EditorAssetLibrary
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
fit = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "BB_02___Fittings_and_signage_001"][0]
inv = unreal.MathLibrary.invert_transform(fit.get_actor_transform())
# box -> mesh local (yaw 90, uniform scale: an axis-aligned box stays axis-aligned)
a = unreal.MathLibrary.transform_location(inv, BOX_MIN)
b = unreal.MathLibrary.transform_location(inv, BOX_MAX)
LMIN = unreal.Vector(min(a.x, b.x), min(a.y, b.y), min(a.z, b.z))
LMAX = unreal.Vector(max(a.x, b.x), max(a.y, b.y), max(a.z, b.z))
sm = unreal.load_asset(MESH)
bs_before = sme.get_lod_build_settings(sm, 0)
md = sm.get_static_mesh_description(0)
tris_before = md.get_triangle_count()

vin = {}


def inside_vi(vi):
    k = vi.id_value
    r = vin.get(k)
    if r is None:
        p = md.get_vertex_position(md.get_vertex_instance_vertex(vi))
        r = LMIN.x <= p.x <= LMAX.x and LMIN.y <= p.y <= LMAX.y and LMIN.z <= p.z <= LMAX.z
        vin[k] = r
    return r


dead = []
for i in range(md.get_polygon_count()):
    pid = unreal.PolygonID(i)
    if not md.is_polygon_valid(pid):
        continue
    if all(inside_vi(v) for v in md.get_polygon_vertex_instances(pid)):
        dead.append(i)
print("polygons", md.get_polygon_count(), "to delete", len(dead), "local box", LMIN, LMAX)
if len(dead) > 3000:
    raise SystemExit("unexpected count - stop")
for i in dead:
    md.delete_polygon(unreal.PolygonID(i))

if dead:
  at = unreal.AssetToolsHelpers.get_asset_tools()
  TMP = "/Game/BeatBreaker/Temp/SM_TmpFittingsCut"
  if eal.does_asset_exist(TMP):
      eal.delete_asset(TMP)
  tmp = at.create_asset("SM_TmpFittingsCut", "/Game/BeatBreaker/Temp", unreal.StaticMesh, None)
  tmp.set_editor_property("static_materials", list(sm.static_materials))
  tmp.build_from_static_mesh_descriptions([md], False, False)
  print("tmp tris", tmp.get_static_mesh_description(0).get_triangle_count(), "slots", len(tmp.static_materials))
  if len(tmp.static_materials) != len(sm.static_materials):
      raise SystemExit("slot mismatch - stop")
  r = sme.set_lod_from_static_mesh(sm, 0, tmp, 0, True)
  print("set_lod_from_static_mesh ->", r)
  sme.set_lod_build_settings(sm, 0, bs_before)
  eal.save_loaded_asset(sm, False)
  print("tris after", sm.get_static_mesh_description(0).get_triangle_count(), "(before %d)" % tris_before, "slots", len(sm.static_materials))
  eal.delete_asset(TMP)

SRC = "/Game/BB_Layout/BB_Backstage_Layout/Materials/"
smc = fit.get_component_by_class(unreal.StaticMeshComponent)
for i, name in ((2, "Brushed_aluminium"), (3, "Graphite___powder_coated_steel"), (4, "BB___Auxiliary_blue")):
    smc.set_material(i, unreal.load_asset(SRC + name))
print("slots", [m.get_name() if m else None for m in smc.get_materials()][:6])
# F spot onto the robot you actually fight (PracticeRobot stands at TP_RobotFight until the fight starts)
acts = {x.get_actor_label(): x for x in eas.get_all_level_actors()}
spot = acts["Spot_RehearsalRobot"]
spot.modify()                      # moving an existing actor from Python does not mark the level dirty by itself
smc.modify()
r = acts["PracticeRobot"].get_actor_location()
spot.set_actor_location(unreal.Vector(r.x, r.y, spot.get_actor_location().z), False, False)
print("spot ->", spot.get_actor_location())
# NOTE moved actors only reach the disk if modify() was called; save L_E explicitly (it is a sublevel of L_B)
les.set_current_level_by_name("L_E_Backstage")
print("saved L_E", les.save_current_level(), "dirty", les.save_all_dirty_levels())
# [AI] 끝
