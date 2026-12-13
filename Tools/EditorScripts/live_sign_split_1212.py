# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# (2026-12-12, user: the "LIVE LINK" picture on the live monitor covers Eve during the call.)
# The standby sign (letters + level bars) is part of the signage layout BB_02___Fittings_and_signage_001 and sits
# ~12 cm in front of the live screen. This script rebuilds that layout's scaled copy FROM ITS ORIGINAL MESH (same
# piece move as archive_props_scale_1212: pieces in SCREEN_BOX scaled x0.654 about the desk pivot) and puts the sign
# pieces into their own actor LiveLink_Sign, which the live link scene hides (archive_scene_1212).
# Never deletes an asset that may be in use: every run writes new asset names (_S1212_vN / SM_LiveLinkSign_vN).
# Run after archive_props_scale_1212 (it replaces that script's BB_02___Fittings_and_signage_001 result).
# v2 (2026-12-12 feedback 7: small things floating in the archive room): the layout is a triangle soup, so the move went
# triangle by triangle and things overhanging the old desk front stayed at the old desk height. Now: weld first (pieces =
# whole objects), the desk zone reaches 12280 (overhangs), and small flat objects with air under them in the archive
# room drop onto what is below (as archive_props_fix_1212 does for the props / cables).
F = 0.654
P_DESK = unreal.Vector(12017.0, -65.0, 234.0)
SCREEN_BOX = ((12012, -690, 236), (12280, 570, 530))   # v2: the whole old desk volume (front-face labels too), not the floor
ROOM = ((11990, -720, 236), (12900, 760, 440))   # archive room: where the drop check runs
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
SIGN_BOX = ((12084, -45, 330), (12110, 75, 420))     # in front of the live screen plane (x 12080.4)
LAYOUT = "BB_02___Fittings_and_signage_001"
SIGN = "LiveLink_Sign"
DIR = "/Game/BeatBreaker/Layout/Scaled1212/"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eal = unreal.EditorAssetLibrary
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
MQ = unreal.GeometryScript_MeshQueries
ME = unreal.GeometryScript_MeshEdits
MT = unreal.GeometryScript_MeshTransforms

lay = A[LAYOUT]
comp = lay.static_mesh_component
src_path = None
for t in lay.tags:
    if str(t).startswith("bbsrc1212:"):
        src_path = str(t)[len("bbsrc1212:"):]
src = unreal.load_asset(src_path)
print("original mesh", src.get_path_name())
T = comp.get_world_transform()
inv = T.inverse()


def within(lo, hi, box):
    (x0, y0, z0), (x1, y1, z1) = box
    return lo.x >= x0 and lo.y >= y0 and lo.z >= z0 and hi.x <= x1 and hi.y <= y1 and hi.z <= z1


def wbox(p, T):
    bb = MQ.get_mesh_bounding_box(p)
    q1, q2 = T.transform_location(bb.min), T.transform_location(bb.max)
    return (unreal.Vector(min(q1.x, q2.x), min(q1.y, q2.y), min(q1.z, q2.z)), unreal.Vector(max(q1.x, q2.x), max(q1.y, q2.y), max(q1.z, q2.z)))


dm = unreal.DynamicMesh()
dm, _ = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
_wo = unreal.GeometryScriptWeldEdgesOptions()
_wo.set_editor_property("tolerance", 0.05)
dm = unreal.GeometryScript_MeshRepair.weld_mesh_edges(dm, _wo)
pool = unreal.DynamicMeshPool()
res = unreal.GeometryScript_MeshDecomposition.split_mesh_by_components(dm, pool)
parts = [x for x in res if isinstance(x, (list, unreal.Array))][0] if isinstance(res, tuple) else res
pl = inv.transform_location(P_DESK)
move = unreal.Transform(location=pl * (1.0 - F), rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(F, F, F))
keep, sign = unreal.DynamicMesh(), unreal.DynamicMesh()
nm = ns = nd = 0
boxes = []
for p in parts:
    lo, hi = wbox(p, T)
    c = (lo + hi) * 0.5
    (x0, y0, z0), (x1, y1, z1) = SCREEN_BOX
    if x0 <= c.x <= x1 and y0 <= c.y <= y1 and z0 <= c.z <= z1 and (lo.z > 237.0 or hi.z > 274.0):
        MT.transform_mesh(p, move); nm += 1
        lo, hi = wbox(p, T)
    boxes.append((lo, hi))


def ground(px, py, z):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(px, py, z + 0.5), unreal.Vector(px, py, z - 400), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                               True, [lay] + ([A[SIGN]] if SIGN in A else []), unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return t[4].z if t and t[0] else None


for i, p in enumerate(parts):
    lo, hi = boxes[i]
    ext = hi - lo
    c = (lo + hi) * 0.5
    (x0, y0, z0), (x1, y1, z1) = ROOM
    if not (x0 <= c.x <= x1 and y0 <= c.y <= y1 and z0 <= lo.z <= z1) or max(ext.x, ext.y) > 60 or min(ext.x, ext.y) < 1.5 or ext.z > 14 or ext.z > 0.7 * max(ext.x, ext.y):
        continue
    sup = None
    for (px, py) in ((c.x, c.y), (lo.x + ext.x * 0.3, c.y), (hi.x - ext.x * 0.3, c.y), (c.x, lo.y + ext.y * 0.3), (c.x, hi.y - ext.y * 0.3)):
        g = ground(px, py, lo.z)
        if g is not None:
            sup = g if sup is None else max(sup, g)
    for j, (lo2, hi2) in enumerate(boxes):
        if j != i and lo2.x <= c.x <= hi2.x and lo2.y <= c.y <= hi2.y and hi2.z <= lo.z + 0.5 and (hi2 - lo2).z < 60:
            sup = hi2.z if sup is None else max(sup, hi2.z)
    if sup is not None and 2.0 < lo.z - sup < 60.0:   # (more = a surface without collision under it, e.g. the console)
        gap = lo.z - sup
        print("  drop c(%.0f,%.0f) z %.0f ext(%.0f,%.0f,%.0f) gap %.1f" % (c.x, c.y, lo.z, ext.x, ext.y, ext.z, gap))
        MT.translate_mesh(p, inv.transform_location(lo - unreal.Vector(0, 0, gap - 0.1)) - inv.transform_location(lo))
        boxes[i] = (lo - unreal.Vector(0, 0, gap - 0.1), hi - unreal.Vector(0, 0, gap - 0.1))
        nd += 1
for i, p in enumerate(parts):
    lo, hi = boxes[i]
    if within(lo, hi, SIGN_BOX):
        ME.append_mesh(sign, p, unreal.Transform()); ns += 1
    else:
        ME.append_mesh(keep, p, unreal.Transform())
print("pieces", len(parts), "moved", nm, "dropped", nd, "sign", ns)


def fresh(base):
    i = 1
    while eal.does_asset_exist("%s_v%d" % (base, i)):
        i += 1
    return "%s_v%d" % (base, i)


def make(mesh, path, collision):
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in [("enable_nanite", src.get_editor_property("nanite_settings").enabled), ("enable_collision", collision),
                 ("enable_recompute_normals", False), ("enable_recompute_tangents", False)]:
        try:
            opts.set_editor_property(k, v)
        except Exception as e:
            print("opt", k, e)
    sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opts)
    sm.set_editor_property("static_materials", src.get_editor_property("static_materials"))
    if collision:
        sm.get_editor_property("body_setup").set_editor_property("collision_trace_flag", src.get_editor_property("body_setup").get_editor_property("collision_trace_flag"))
    eal.save_loaded_asset(sm)
    return sm


lay_sm = make(keep, fresh(DIR + LAYOUT + "_S1212"), True)
comp.set_static_mesh(lay_sm)
sign_sm = make(sign, fresh(DIR + "SM_LiveLinkSign"), False)
if SIGN in A:
    eas.destroy_actor(A[SIGN])
s = eas.spawn_actor_from_class(unreal.StaticMeshActor, T.translation, T.rotation.rotator())
s.set_actor_label(SIGN)
s.set_folder_path(lay.get_folder_path())
s.set_actor_scale3d(T.scale3d)
s.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
s.static_mesh_component.set_static_mesh(sign_sm)
s.set_actor_enable_collision(False)
# (feedback 8) the sign actor is new on every run: put it (back) in Act_LiveLink's HideActors, or the old entry points
# at the destroyed actor and the sign stays in front of Eve during the call
act = A["Act_LiveLink"]
hl = [x for x in act.get_editor_property("hide_actors") if x and x != A.get(SIGN)]
act.set_editor_property("hide_actors", hl + [s])
les.save_current_level()
print("layout ->", lay_sm.get_name(), "| sign ->", sign_sm.get_name())
# [AI] 끝
