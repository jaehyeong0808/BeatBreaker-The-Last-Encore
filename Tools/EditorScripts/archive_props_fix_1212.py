# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# (2026-12-12 feedback 7, user screenshot: small things floating in the archive room.)
# Cause: archive_props_scale_1212 shrank the desk (x0.654) and moved the story props / cables that sat on it, but those
# layout meshes are triangle soups (every triangle its own piece), so it moved triangle by triangle: a pen or note that
# crossed the edge of the desk zone moved only partly, and things overhanging the old desk front stayed at the old desk
# height (126 cm) -> floating in front of the new 82 cm desk.
# Fix: rebuild BB_CR_03_STORY_PROPS_S1212 / BB_CR_04_CABLES_WEAR_S1212 from the original meshes (bbsrc1212: tag):
#  1. weld the soup (pieces = real objects: 14120 tris -> 102 objects, 9360 -> 65)
#  2. move whole objects by their centre (same zones / pivots / factor as archive_props_scale_1212)
#  3. any small, flat object that still has air under it drops onto what is below (the desk, the floor or another prop)
# Does not touch the signage layout (no need to re-run live_sign_split_1212). Re-runnable.
DRY = False
F = 0.654
FLOOR = 234.0
P_DESK = unreal.Vector(12017.0, -65.0, FLOOR)
P_RACK = unreal.Vector(12552.0, 728.0, FLOOR)
P_CHAIR = unreal.Vector(12343.0, 377.0, FLOOR)
DESK_TOP_BOX = ((12012, -690, 236), (12280, 570, 530))     # the whole old desk volume (overhangs, front face), not the floor
RACK_BOX = ((12228, 568, 236), (12878, 742, 600))
CHAIR_BOX = ((12292, 326, 236), (12395, 428, 402))
DIR = "/Game/BeatBreaker/Layout/Scaled1212"

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
MT = unreal.GeometryScript_MeshTransforms
MQ = unreal.GeometryScript_MeshQueries
ME = unreal.GeometryScript_MeshEdits


def tag_get(a, key):
    for t in a.tags:
        if str(t).startswith(key):
            return str(t)[len(key):]
    return None


def inside(p, box):
    (x0, y0, z0), (x1, y1, z1) = box
    return x0 <= p.x <= x1 and y0 <= p.y <= y1 and z0 <= p.z <= z1


def world_box(c, T):
    bb = MQ.get_mesh_bounding_box(c)
    pts = [T.transform_location(unreal.Vector(x, y, z)) for x in (bb.min.x, bb.max.x) for y in (bb.min.y, bb.max.y) for z in (bb.min.z, bb.max.z)]
    lo = unreal.Vector(min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))
    hi = unreal.Vector(max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))
    return lo, hi


def ground_below(px, py, z, ignore):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(px, py, z + 0.5), unreal.Vector(px, py, z - 400), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                               True, ignore, unreal.DrawDebugTrace.NONE, True)
    if not h:
        return None
    t = h.to_tuple()
    return t[4].z if t[0] else None


def rebuild(label, zones):
    a = A[label]
    comp = a.static_mesh_component
    src = unreal.load_asset(tag_get(a, "bbsrc1212:"))
    T = comp.get_world_transform()
    inv = T.inverse()
    dm = unreal.DynamicMesh()
    dm, _ = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    n0 = dm.get_triangle_count()
    wo = unreal.GeometryScriptWeldEdgesOptions()
    wo.set_editor_property("tolerance", 0.05)
    dm = unreal.GeometryScript_MeshRepair.weld_mesh_edges(dm, wo)
    res = unreal.GeometryScript_MeshDecomposition.split_mesh_by_components(dm, unreal.DynamicMeshPool())
    comps = [x for x in res if isinstance(x, (list, unreal.Array))][0] if isinstance(res, tuple) else res
    # 2. whole objects follow their zone
    moved = [0] * len(zones)
    for c in comps:
        lo, hi = world_box(c, T)
        ctr = (lo + hi) * 0.5
        for i, (box, piv) in enumerate(zones):
            if inside(ctr, box) and (lo.z > FLOOR + 3.0 or hi.z > FLOOR + 40.0 or box is CHAIR_BOX):   # (cables from the floor up to the desk top follow too: the pivot is on the floor)
                pl = inv.transform_location(piv)
                MT.transform_mesh(c, unreal.Transform(location=pl * (1.0 - F), rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(F, F, F)))
                moved[i] += 1
                break
    # 3. drop small flat objects that float (supports: other actors, or the top of another object of this mesh)
    boxes = [world_box(c, T) for c in comps]
    dropped = 0
    for i, c in enumerate(comps):
        lo, hi = boxes[i]
        ext = hi - lo
        if max(ext.x, ext.y) > 60 or ext.z > 14 or lo.z < FLOOR + 1.5 or lo.z > FLOOR + 200:
            continue
        # not the chair (its parts rest on each other by shape, not by box) and not upright things (wall labels, wheels)
        if inside((lo + hi) * 0.5, CHAIR_BOX) or ext.z > 0.7 * max(ext.x, ext.y):
            continue
        cx, cy = (lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5
        support = None
        for (px, py) in ((cx, cy), (lo.x + ext.x * 0.3, cy), (hi.x - ext.x * 0.3, cy), (cx, lo.y + ext.y * 0.3), (cx, hi.y - ext.y * 0.3)):
            g = ground_below(px, py, lo.z, [a])
            if g is not None:
                support = g if support is None else max(support, g)
        for j, (lo2, hi2) in enumerate(boxes):
            if j != i and lo2.x <= cx <= hi2.x and lo2.y <= cy <= hi2.y and hi2.z <= lo.z + 0.5 and (hi2 - lo2).z < 60:
                support = hi2.z if support is None else max(support, hi2.z)
        if support is None:
            continue
        gap = lo.z - support
        if gap > 2.0:
            print("   drop %-4d c(%.0f,%.0f) z %.0f ext(%.0f,%.0f,%.0f) gap %.1f" % (i, cx, cy, lo.z, ext.x, ext.y, ext.z, gap))
            dz = inv.transform_location(lo - unreal.Vector(0, 0, gap - 0.1)) - inv.transform_location(lo)
            MT.translate_mesh(c, dz)
            boxes[i] = (lo - unreal.Vector(0, 0, gap - 0.1), hi - unreal.Vector(0, 0, gap - 0.1))
            dropped += 1
    print("  %s: %d tris -> %d objects, moved per zone %s, dropped %d" % (label, n0, len(comps), moved, dropped))
    if DRY:
        return
    out = unreal.DynamicMesh()
    for c in comps:
        ME.append_mesh(out, c, unreal.Transform())
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in [("enable_nanite", src.get_editor_property("nanite_settings").enabled), ("enable_collision", True), ("enable_recompute_normals", False), ("enable_recompute_tangents", False)]:
        opts.set_editor_property(k, v)
    path = DIR + "/" + label + "_S1212"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        comp.set_static_mesh(src)
        unreal.EditorAssetLibrary.delete_asset(path)
    sm, _o = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(out, path, opts)
    sm.set_editor_property("static_materials", src.get_editor_property("static_materials"))
    bs, sbs = sm.get_editor_property("body_setup"), src.get_editor_property("body_setup")
    if bs and sbs:
        bs.set_editor_property("collision_trace_flag", sbs.get_editor_property("collision_trace_flag"))
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
    comp.set_static_mesh(sm)
    print("  ", label, "->", sm.get_name(), sm.get_num_triangles(0), "tris")


rebuild("BB_CR_03_STORY_PROPS", [(DESK_TOP_BOX, P_DESK), (RACK_BOX, P_RACK), (CHAIR_BOX, P_CHAIR)])
rebuild("BB_CR_04_CABLES_WEAR", [(DESK_TOP_BOX, P_DESK), (RACK_BOX, P_RACK)])
if not DRY:
    les.save_current_level()
print("done")
# [AI] 끝
