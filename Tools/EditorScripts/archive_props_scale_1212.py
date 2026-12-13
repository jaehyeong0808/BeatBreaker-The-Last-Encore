# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# (2026-12-12 v3, user: the archive-room equipment is big next to the people.) The control-room layout came in at
# 1.3x with the rest of the map; the desk top stood at 126 cm and the monitors reached 270 cm (people are 178 cm).
# Scale the equipment to 0.85 (x0.654) and keep it where it stands:
#  - control desk (BB_CR_01): against its wall (back edge x 12017), centred, on the floor -> desk top 82 cm
#  - archive racks (BB_CR_02): against their wall (y 728), on the floor -> 230 cm
#  - story props / cables (BB_CR_03 / 04 are triangle soups): new mesh copies (_S1212) where the vertices on the desk top
#    follow the desk, the ones on the racks follow the racks and the desk chair shrinks where it stands
#  - everything that belongs to the desk follows it (monitor spill lights, Eve's live screen + cover + glow, monitor
#    collision, terminal interact spot / markers, monitor close-up cameras)
# Re-runnable: original transforms are kept in actor tags (bborig1212:), original meshes in bbsrc1212:.
# !! (2026-12-12) After re-running this, run live_sign_split_1212 again: it rebuilds the signage layout
#    (BB_02___Fittings_and_signage_001) with the same screen move AND takes the "LIVE LINK" sign out into LiveLink_Sign
#    (hidden by Act_LiveLink). This script alone would put the sign back in front of Eve's live screen.
F = 0.654
FLOOR = 234.0
P_DESK = unreal.Vector(12017.0, -65.0, FLOOR)
P_RACK = unreal.Vector(12552.0, 728.0, FLOOR)
P_CHAIR = unreal.Vector(12343.0, 377.0, FLOOR)
DESK_TOP_BOX = ((12012, -690, 300), (12215, 570, 530))
RACK_BOX = ((12228, 568, 236), (12878, 742, 600))
CHAIR_BOX = ((12292, 326, 236), (12395, 428, 402))
DIR = "/Game/BeatBreaker/Layout/Scaled1212"

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
MS = unreal.GeometryScript_MeshSelection
MT = unreal.GeometryScript_MeshTransforms


def tag_get(a, key):
    for t in a.tags:
        s = str(t)
        if s.startswith(key):
            return s[len(key):]
    return None


def tag_set(a, key, val):
    tags = [t for t in a.tags if not str(t).startswith(key)]
    tags.append(unreal.Name(key + val))
    a.tags = tags


def original(a):
    """original (location, scale) of an actor, recorded the first time"""
    s = tag_get(a, "bborig1212:")
    if s is None:
        l, sc = a.get_actor_location(), a.get_actor_scale3d()
        tag_set(a, "bborig1212:", "%.3f,%.3f,%.3f,%.4f,%.4f,%.4f" % (l.x, l.y, l.z, sc.x, sc.y, sc.z))
        return l, sc
    v = [float(x) for x in s.split(",")]
    return unreal.Vector(v[0], v[1], v[2]), unreal.Vector(v[3], v[4], v[5])


def about(p, pivot, f=F, xy_only=False):
    q = pivot + (p - pivot) * f
    if xy_only:
        q.z = p.z
    return q


def place(label, pivot, scale=False, xy_only=False):
    a = A.get(label)
    if a is None:
        print("  missing", label)
        return
    l, sc = original(a)
    a.set_actor_location(about(l, pivot, xy_only=xy_only), False, False)
    a.set_actor_scale3d(sc * F if scale else sc)
    nl = a.get_actor_location()
    print("  %-32s (%.0f,%.0f,%.0f) -> (%.0f,%.0f,%.0f)%s" % (label, l.x, l.y, l.z, nl.x, nl.y, nl.z, "  scaled" if scale else ""))


# ---- whole-actor equipment
print("desk / racks")
place("BB_CR_01_CONTROL_DESK", P_DESK, scale=True)
place("BB_CR_02_ARCHIVE_RACKS", P_RACK, scale=True)

# ---- things that belong to the desk
for lab, sc, xy in (("LiveMonitor_Eve", True, False), ("LiveLink_ScreenCover", True, False), ("LiveLink_Glow", False, False),
                    ("Col_Detail_13", True, False), ("Col_Detail_14", True, False),
                    ("BBL_Greenarchivemonitorspill", False, False), ("BBL_Secondarymonitorspill", False, False),
                    ("BBL_Archive_desktaskpool", False, True),
                    ("Live_MonitorCam", False, False), ("Cam_Inspect_ArchiveTerminal", False, False),
                    ("MK_CR_ArchiveInteract", False, True), ("MK_BB_ArchiveTerminal", False, True),
                    ("Spot_ArchiveTerminal", False, True)):
    place(lab, P_DESK, scale=sc, xy_only=xy)


# ---- triangle-soup layouts: vertex edits on copies
def box_local(inv, box):
    (x0, y0, z0), (x1, y1, z1) = box
    lo = inv.transform_location(unreal.Vector(x0, y0, z0))
    hi = inv.transform_location(unreal.Vector(x1, y1, z1))
    return unreal.Box(unreal.Vector(min(lo.x, hi.x), min(lo.y, hi.y), min(lo.z, hi.z)), unreal.Vector(max(lo.x, hi.x), max(lo.y, hi.y), max(lo.z, hi.z)))


ME = unreal.GeometryScript_MeshEdits
MQ = unreal.GeometryScript_MeshQueries


def inside(p, box):
    (x0, y0, z0), (x1, y1, z1) = box
    return x0 <= p.x <= x1 and y0 <= p.y <= y1 and z0 <= p.z <= z1


def move_components(dm, T, inv, boxes):
    """v2: whole connected pieces move (a piece whose centre is in a zone gets that zone's scale), so nothing stretches
    between a moved and an unmoved vertex (v1 moved single vertices: cables / a sign got pulled into long strips)"""
    xs = [b[0][0][0] for b in boxes] + [b[0][1][0] for b in boxes]
    ys = [b[0][0][1] for b in boxes] + [b[0][1][1] for b in boxes]
    zs = [b[0][0][2] for b in boxes] + [b[0][1][2] for b in boxes]
    coarse = ((min(xs) - 80, min(ys) - 80, min(zs) - 80), (max(xs) + 80, max(ys) + 80, max(zs) + 80))
    dm, sel = MS.select_mesh_elements_in_box(dm, box_local(inv, coarse), unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 1)
    dm, sel = MS.expand_mesh_selection_to_connected(dm, sel)
    part = unreal.DynamicMesh()
    r = unreal.GeometryScript_MeshDecomposition.copy_mesh_selection_to_mesh(dm, part, sel)
    part = r[1] if isinstance(r, tuple) else part
    dm, ndel = ME.delete_selected_triangles_from_mesh(dm, sel)
    res = unreal.GeometryScript_MeshDecomposition.split_mesh_by_components(part, unreal.DynamicMeshPool())
    comps = [x for x in res if isinstance(x, (list, unreal.Array))][0] if isinstance(res, tuple) else res
    counts = [0] * len(boxes)
    for c in comps:
        bb = MQ.get_mesh_bounding_box(c)
        ctr = T.transform_location((bb.min + bb.max) * 0.5)
        for i, (box, piv) in enumerate(boxes):
            if inside(ctr, box):
                pl = inv.transform_location(piv)
                xf = unreal.Transform(location=pl * (1.0 - F), rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(F, F, F))
                MT.transform_mesh(c, xf)
                counts[i] += 1
                break
        ME.append_mesh(dm, c, unreal.Transform())
    print("   pieces near the zones:", len(comps), "moved per zone:", counts)
    return dm


def rebuild(label, boxes):
    a = A[label]
    comp = a.static_mesh_component
    src_path = tag_get(a, "bbsrc1212:")
    src = unreal.load_asset(src_path) if src_path else comp.get_editor_property("static_mesh")
    if not src_path:
        tag_set(a, "bbsrc1212:", src.get_path_name())
    T = comp.get_world_transform()
    inv = T.inverse()
    dm = unreal.DynamicMesh()
    dm, _ = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    n0 = dm.get_triangle_count()
    dm = move_components(dm, T, inv, boxes)
    print("  %s tris %d -> %d" % (label, n0, dm.get_triangle_count()))
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in [("enable_nanite", src.get_editor_property("nanite_settings").enabled), ("enable_collision", True), ("enable_recompute_normals", False), ("enable_recompute_tangents", False)]:
        try:
            opts.set_editor_property(k, v)
        except Exception as e:
            print("opt", k, e)
    path = DIR + "/" + label.replace(".", "_") + "_S1212"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        comp.set_static_mesh(src)
        unreal.EditorAssetLibrary.delete_asset(path)
    sm, out = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    sm.set_editor_property("static_materials", src.get_editor_property("static_materials"))
    # same collision as the source (complex as simple keeps the floor items / chair walkable as before)
    bs = sm.get_editor_property("body_setup")
    sbs = src.get_editor_property("body_setup")
    if bs and sbs:
        bs.set_editor_property("collision_trace_flag", sbs.get_editor_property("collision_trace_flag"))
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
    comp.set_static_mesh(sm)
    print("  ", label, "->", sm.get_name(), sm.get_num_triangles(0), "tris")


print("props")
rebuild("BB_CR_03_STORY_PROPS", [(DESK_TOP_BOX, P_DESK), (RACK_BOX, P_RACK), (CHAIR_BOX, P_CHAIR)])
rebuild("BB_CR_04_CABLES_WEAR", [(DESK_TOP_BOX, P_DESK), (RACK_BOX, P_RACK)])
# the terminal's green "PARTIAL RECOVERY" screen face lives in the signage layout: it must follow its monitor
SCREEN_BOX = ((12060, -690, 300), (12215, 570, 530))
for lab in ("BB_02___Fittings_and_signage_001",):
    if lab in A:
        rebuild(lab, [(SCREEN_BOX, P_DESK)])

les.save_current_level()
print("done")

# [AI] 끝
