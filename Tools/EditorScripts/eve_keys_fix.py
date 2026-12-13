import unreal
# (2026-12-07 home) Eve's keyboard was part of the merged Blender meshes, about 3x too big (3.8 m wide, keys at
# 1.56 m - as tall as Leon) with the keys toward the audience. This cuts the keyboard body (BB_11_INSTRUMENT_DETAILS)
# and its stand (BB_02_STAGE_EQUIPMENT) out into their own meshes, scales them to Leon's size (keys about 1 m high,
# about 1.4 m wide), turns them 180 degrees (keys toward the stage, the player faces the audience) and puts them in
# front of Eve's spot. The originals stay untouched: the two layout actors get "_NoKeys" copies.
# Run once on L_E_Backstage (it checks for EveKeys_Body and stops if it already exists).

DIR = "/Game/BeatBreaker/Props/EveKeys"
FLOOR = 117.0
S = 0.37                    # width / depth scale (3.8 m -> 1.4 m)
KEYS_TOP = FLOOR + 100.0    # top of the keys above the floor
CENTER = unreal.Vector(11075.0, 598.0, 0.0)   # new centre (keys edge about 30 cm in front of Eve at x 11128)

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor)
by_label = {a.get_actor_label(): a for a in actors}
if "EveKeys_Body" in by_label:
    # Re-run: put the original layout meshes back and remove the cut-out actors first.
    for lab, path in [("BB_11_INSTRUMENT_DETAILS", "/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_11_INSTRUMENT_DETAILS"),
                      ("BB_02_STAGE_EQUIPMENT", "/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_02_STAGE_EQUIPMENT"),
                      ("BB_10_ABANDONED_HALL", "/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_10_ABANDONED_HALL")]:
        by_label[lab].static_mesh_component.set_editor_property("static_mesh", unreal.load_asset(path))
    for lab in ["EveKeys_Body", "EveKeys_Stand"]:
        if lab in by_label:
            eas.destroy_actor(by_label[lab])
    actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor)
    by_label = {a.get_actor_label(): a for a in actors}
    print("reverted previous run")

MS = unreal.GeometryScript_MeshSelection
MSQ = unreal.GeometryScript_MeshSelectionQueries
MT = unreal.GeometryScript_MeshTransforms


def load(sm):
    dm = unreal.DynamicMesh()
    dm, out = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    return dm


def local_box(T, lo, hi):
    inv = T.inverse()
    a = inv.transform_location(unreal.Vector(*lo))
    b = inv.transform_location(unreal.Vector(*hi))
    return unreal.Box(unreal.Vector(min(a.x, b.x), min(a.y, b.y), min(a.z, b.z)), unreal.Vector(max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)))


def cut(label, lo, hi, keep_lo=None):
    # Pieces connected to the triangles inside (lo, hi) are removed from the layout mesh. The new part keeps only the
    # triangles of those pieces that lie inside (keep_lo, hi) (default: all), so cables that ran from the keyboard
    # down to the floor disappear instead of hanging in the air.
    a = by_label[label]
    comp = a.static_mesh_component
    sm = comp.get_editor_property("static_mesh")
    T = comp.get_world_transform()
    dm = load(sm)
    dm, sel = MS.select_mesh_elements_in_box(dm, local_box(T, lo, hi), unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 3)
    dm, sel = MS.expand_mesh_selection_to_connected(dm, sel)
    dm, cb, _ = MSQ.get_mesh_selection_bounding_box(dm, sel)
    keep = sel
    if keep_lo:
        dm, inside = MS.select_mesh_elements_in_box(dm, local_box(T, keep_lo, hi), unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 3)
        keep = MS.combine_mesh_selections(sel, inside, unreal.GeometryScriptCombineSelectionMode.INTERSECTION)
        keep = keep[0] if isinstance(keep, tuple) else keep
    part = unreal.DynamicMesh()
    res = unreal.GeometryScript_MeshDecomposition.copy_mesh_selection_to_mesh(dm, part, keep)
    part = res[1] if isinstance(res, tuple) else part
    dm, n = unreal.GeometryScript_MeshEdits.delete_selected_triangles_from_mesh(dm, sel)
    part = MT.transform_mesh(part, T)   # to world space
    p0, p1 = T.transform_location(cb.min), T.transform_location(cb.max)
    print(label, "removed", n, "tris (world x %.0f..%.0f z %.0f..%.0f); part bounds" % (min(p0.x, p1.x), max(p0.x, p1.x), min(p0.z, p1.z), max(p0.z, p1.z)),
          unreal.GeometryScript_MeshQueries.get_mesh_bounding_box(part))
    return a, comp, sm, dm, part


def new_asset(dm, name, src):
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in [("enable_nanite", True), ("enable_collision", False), ("enable_recompute_normals", False), ("enable_recompute_tangents", True)]:
        try:
            opts.set_editor_property(k, v)
        except Exception as e:
            print("opt", k, e)
    path = DIR + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    sm, out = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    sm.set_editor_property("static_materials", src.get_editor_property("static_materials"))
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
    print("asset", path, out)
    return sm


# Keyboard body: keys, case and the back panel ("ECHO / ANALOG 28"), everything above world z 240 (1.23 m over the
# stage floor); the cables connected to the back panel go.
a11, c11, sm11, rest11, body = cut("BB_11_INSTRUMENT_DETAILS", (11150, 380, 240), (11330, 800, 300), keep_lo=(11150, 380, 240))
# Stand: everything connected in the keyboard's footprint.
a02, c02, sm02, rest02, stand = cut("BB_02_STAGE_EQUIPMENT", (11060, 380, 118), (11320, 800, 300))

bb = unreal.GeometryScript_MeshQueries.get_mesh_bounding_box(body)
sb = unreal.GeometryScript_MeshQueries.get_mesh_bounding_box(stand)
body_pivot = unreal.Vector((bb.min.x + bb.max.x) * 0.5, (bb.min.y + bb.max.y) * 0.5, bb.min.z)
stand_pivot = unreal.Vector((bb.min.x + bb.max.x) * 0.5, (bb.min.y + bb.max.y) * 0.5, sb.min.z)
body_h = (bb.max.z - bb.min.z) * S
body_bottom = KEYS_TOP - body_h
# Stand top meets the body bottom (they overlapped a little in the original).
overlap = max(0.0, sb.max.z - bb.min.z)
stand_sz = (body_bottom + overlap * S - FLOOR) / max(sb.max.z - sb.min.z, 1.0)
print("body h %.1f bottom %.1f stand z-scale %.3f" % (body_h, body_bottom, stand_sz))

for dm, piv, scale in [(body, body_pivot, unreal.Vector(S, S, S)), (stand, stand_pivot, unreal.Vector(S, S, stand_sz))]:
    MT.translate_mesh(dm, unreal.Vector(-piv.x, -piv.y, -piv.z))
    MT.rotate_mesh(dm, unreal.Rotator(pitch=0.0, yaw=180.0, roll=0.0), unreal.Vector(0, 0, 0))
    MT.scale_mesh(dm, scale, unreal.Vector(0, 0, 0))

sm_body = new_asset(body, "SM_EveKeys_Body", sm11)
sm_stand = new_asset(stand, "SM_EveKeys_Stand", sm02)
sm_rest11 = new_asset(rest11, "BB_11_INSTRUMENT_DETAILS_NoKeys", sm11)
sm_rest02 = new_asset(rest02, "BB_02_STAGE_EQUIPMENT_NoKeys", sm02)

c11.set_editor_property("static_mesh", sm_rest11)
c02.set_editor_property("static_mesh", sm_rest02)

# Two loose sheets (2 triangles each, BB_10) lay on / leaned against the old keyboard and now hung in the air: removed.
a10, c10, sm10, rest10, _sheet = cut("BB_10_ABANDONED_HALL", (11240, 420, 110), (11420, 600, 330))
c10.set_editor_property("static_mesh", new_asset(rest10, "BB_10_ABANDONED_HALL_NoKeys", sm10))

prof = c11.get_collision_profile_name()
for sm, label, z in [(sm_body, "EveKeys_Body", body_bottom), (sm_stand, "EveKeys_Stand", FLOOR)]:
    act = eas.spawn_actor_from_object(sm, unreal.Vector(CENTER.x, CENTER.y, z), unreal.Rotator(0, 0, 0))
    act.set_actor_label(label)
    act.set_folder_path("BB/Added")
    act.static_mesh_component.set_collision_profile_name(prof)
    print("spawned", label, act.get_actor_location())

# Pawn blocker of the old keyboard (Col_Detail_07, a 1 m cube) -> new footprint.
col = by_label.get("Col_Detail_07")
if col:
    col.set_actor_location(unreal.Vector(CENTER.x, CENTER.y, FLOOR + 50.0), False, False)
    col.set_actor_scale3d(unreal.Vector((bb.max.x - bb.min.x) * S / 100.0, (bb.max.y - bb.min.y) * S / 100.0, 1.0))
    print("col", col.get_actor_location(), col.get_actor_scale3d())
print("done; save the map")
