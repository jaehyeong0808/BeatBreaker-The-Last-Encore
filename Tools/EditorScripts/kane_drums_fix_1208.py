# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-08 home, user feedback) Kane's drum kit was part of the merged Blender layout meshes and too big for him
# (bass drum 1.6 m, cymbals 1.3 m, throne 76 cm above the riser). This cuts every piece standing on the drum riser
# out of BB_02 / BB_07 / BB_11 into three "KaneDrums_*" meshes (one per source mesh, so the material slots stay valid),
# pivot = riser top centre. The three actors sit at that pivot with actor scale S (tune: change the actor scale only).
#  - The orange/black striped cable hanging in front of the bass drum (BB_07, 768 tris, floor -> kit) is removed.
#  - The boom mic in front of the kit pointed its foam head at the audience: turned 180 degrees about its pole, so the
#    head hangs over the rack tom (a tom mic).
#  - Col_Detail_06 (pawn blocker of the kit) shrinks with the kit; a new Col_DrumRiser cylinder (top = riser top)
#    stops Leon / Eve / Kane from sinking into the riser (Leon steps up onto it, the stand-ins' sweep stops at it).
# Re-runnable: the layout actors keep their pre-run mesh in a tag ("bbsrc:<path>") and get it back first.
S = float("__S__") if "__S__"[0] != "_" else 0.65
DIR = "/Game/BeatBreaker/Props/KaneDrums"
P = unreal.Vector(11286.5, -513.5, 147.0)     # riser top centre
R_KIT = 300.0
MIC_BOX = ((11015.0, -555.0, 118.0), (11116.0, -418.0, 346.0))
MIC_POLE = unreal.Vector(11110.0, -523.0, 0.0)
SRC = ["BB_02_STAGE_EQUIPMENT", "BB_07_EQUIPMENT_DETAIL", "BB_11_INSTRUMENT_DETAILS"]

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MS = unreal.GeometryScript_MeshSelection
MT = unreal.GeometryScript_MeshTransforms
MQ = unreal.GeometryScript_MeshQueries
ME = unreal.GeometryScript_MeshEdits
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

# ---- re-run: restore
for lab in SRC:
    a = acts[lab]
    tags = [str(t) for t in a.tags]
    src = [t[6:] for t in tags if t.startswith("bbsrc:")]
    if src:
        a.static_mesh_component.set_editor_property("static_mesh", unreal.load_asset(src[0]))
    else:
        a.tags = list(a.tags) + [unreal.Name("bbsrc:" + a.static_mesh_component.get_editor_property("static_mesh").get_path_name().split(".")[0])]
for lab in list(acts):
    if lab.startswith("KaneDrums_") or lab == "Col_DrumRiser":
        eas.destroy_actor(acts.pop(lab))


def wbox(b, T):
    xs, ys, zs = [], [], []
    for x in (b.min.x, b.max.x):
        for y in (b.min.y, b.max.y):
            for z in (b.min.z, b.max.z):
                p = T.transform_location(unreal.Vector(x, y, z))
                xs.append(p.x); ys.append(p.y); zs.append(p.z)
    return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)


def is_kit(bb):
    x0, y0, z0, x1, y1, z1 = bb
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    return (math.hypot(cx - P.x, cy - P.y) <= R_KIT and max(x1 - x0, y1 - y0) < 400.0
            and z1 >= 150.0 and z0 >= 118.0 and z1 <= 430.0)


def in_box(bb, box):
    (a0, b0, c0), (a1, b1, c1) = box
    return bb[0] >= a0 and bb[1] >= b0 and bb[2] >= c0 and bb[3] <= a1 and bb[4] <= b1 and bb[5] <= c1


def new_asset(dm, name, src_sm):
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
    sm.set_editor_property("static_materials", src_sm.get_editor_property("static_materials"))
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
    return sm


kit_actors = []
for lab in SRC:
    a = acts[lab]
    comp = a.static_mesh_component
    sm = comp.get_editor_property("static_mesh")
    T = comp.get_world_transform()
    inv = T.inverse()
    dm = unreal.DynamicMesh()
    dm, _ = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    n0 = dm.get_triangle_count()
    lo = inv.transform_location(unreal.Vector(P.x - 320, P.y - 320, 100))
    hi = inv.transform_location(unreal.Vector(P.x + 320, P.y + 320, 440))
    box = unreal.Box(unreal.Vector(min(lo.x, hi.x), min(lo.y, hi.y), min(lo.z, hi.z)), unreal.Vector(max(lo.x, hi.x), max(lo.y, hi.y), max(lo.z, hi.z)))
    dm, sel = MS.select_mesh_elements_in_box(dm, box, unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 3)
    dm, sel = MS.expand_mesh_selection_to_connected(dm, sel)
    part = unreal.DynamicMesh()
    r = unreal.GeometryScript_MeshDecomposition.copy_mesh_selection_to_mesh(dm, part, sel)
    part = r[1] if isinstance(r, tuple) else part
    dm, ndel = ME.delete_selected_triangles_from_mesh(dm, sel)
    res = unreal.GeometryScript_MeshDecomposition.split_mesh_by_components(part, unreal.DynamicMeshPool())
    comps = [x for x in res if isinstance(x, (list, unreal.Array))][0] if isinstance(res, tuple) else res
    kit = unreal.DynamicMesh()
    back = unreal.DynamicMesh()
    nk = nb = nm = nc = 0
    for c in comps:
        bb = wbox(MQ.get_mesh_bounding_box(c), T)
        if lab == "BB_07_EQUIPMENT_DETAIL" and c.get_triangle_count() == 768 and bb[2] < 116.0:
            nc += 1
            continue    # striped cable: gone
        if is_kit(bb):
            MT.transform_mesh(c, T)          # to world
            if lab == "BB_07_EQUIPMENT_DETAIL" and in_box(bb, MIC_BOX):
                MT.rotate_mesh(c, unreal.Rotator(pitch=0.0, yaw=180.0, roll=0.0), MIC_POLE)
                nm += 1
            MT.translate_mesh(c, unreal.Vector(-P.x, -P.y, -P.z))
            ME.append_mesh(kit, c, unreal.Transform())
            nk += 1
        else:
            ME.append_mesh(back, c, unreal.Transform())
            nb += 1
    ME.append_mesh(dm, back, unreal.Transform())
    print(lab, "tris", n0, "region", ndel, "kit pieces", nk, "(mic %d)" % nm, "kept", nb, "cable", nc,
          "kit tris", kit.get_triangle_count(), "rest tris", dm.get_triangle_count())
    short = lab.split("_")[1]
    kit_sm = new_asset(kit, "SM_KaneDrums_" + short, sm)
    rest_sm = new_asset(dm, sm.get_name() + "_NoDrums", sm)
    comp.set_editor_property("static_mesh", rest_sm)
    k = eas.spawn_actor_from_object(kit_sm, P, unreal.Rotator(0, 0, 0))
    k.set_actor_label("KaneDrums_" + short)
    k.set_folder_path("BB/Added")
    k.set_actor_scale3d(unreal.Vector(S, S, S))
    k.static_mesh_component.set_collision_profile_name("NoCollision")
    kit_actors.append(k)

# ---- blockers
c6 = acts.get("Col_Detail_06")
if c6:
    tags = [str(t) for t in c6.tags]
    orig = [t for t in tags if t.startswith("bborig:")]
    if orig:
        v = [float(x) for x in orig[0][7:].split(",")]
        c6.set_actor_location(unreal.Vector(v[0], v[1], v[2]), False, False)
        c6.set_actor_scale3d(unreal.Vector(v[3], v[4], v[5]))
    else:
        l, s = c6.get_actor_location(), c6.get_actor_scale3d()
        c6.tags = list(c6.tags) + [unreal.Name("bborig:%.2f,%.2f,%.2f,%.4f,%.4f,%.4f" % (l.x, l.y, l.z, s.x, s.y, s.z))]
    l, s = c6.get_actor_location(), c6.get_actor_scale3d()
    nl = unreal.Vector(P.x + (l.x - P.x) * S, P.y + (l.y - P.y) * S, l.z)
    c6.set_actor_location(nl, False, False)
    c6.set_actor_scale3d(unreal.Vector(s.x * S, s.y * S, s.z))
    print("Col_Detail_06", c6.get_actor_location(), c6.get_actor_scale3d())
    rb = eas.duplicate_actor(c6)
    rb.set_actor_label("Col_DrumRiser")
    rb.static_mesh_component.set_editor_property("static_mesh", unreal.load_asset("/Engine/BasicShapes/Cylinder"))
    rb.set_actor_rotation(unreal.Rotator(0, 0, 0), False)
    rb.set_actor_location(unreal.Vector(P.x, P.y, (117.0 + P.z) * 0.5), False, False)
    rb.set_actor_scale3d(unreal.Vector(6.06, 6.06, (P.z - 117.0) / 100.0))
    rb.tags = [t for t in rb.tags if not str(t).startswith("bborig:")]
    print("Col_DrumRiser", rb.get_actor_location(), rb.get_actor_scale3d(), rb.static_mesh_component.get_collision_profile_name(),
          "hidden", rb.is_hidden_ed(), rb.get_editor_property("hidden") if True else "")

# Throne / Kane mark after scaling (the throne seat was centred at about (11417, -513), top z 222).
seat = unreal.Vector(P.x + (11417.0 - P.x) * S, P.y + (-513.0 - P.y) * S, P.z + (222.0 - P.z) * S)
print("seat now", seat, "seat height above riser %.1f" % (seat.z - P.z))
# [AI] 끝
