# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# (2026-12-12 v3, user: "드럼 치는 케인 ... 드럼에 다리가 묻혀있어")
# The snare in front of Kane's throne was 72 cm across (twice a real snare even after the 0.58 kit scale) with its head
# at z 204 = his knee height, so his left thigh went straight into it. Shrink it to 0.5 (36 cm, a real 14" snare) and
# set it just in front of his knees, head a little higher (216), clear of the bass drum on his right; its stand legs
# follow and a new post carries it. The kit meshes are triangle soups (KaneDrums_02 shell / heads, _07 lugs, _11 hoops):
# whole connected pieces inside the old snare cylinder are moved on new mesh copies (*_S1212).
# Re-runnable: the original mesh is kept in the actor tag bbsrc1212:.
S = 0.5
P0 = unreal.Vector(11309.0, -438.0, 204.0)      # old snare head centre
P1 = unreal.Vector(11295.0, -447.0, 216.0)      # new snare head centre (Kane's hips at (11367,-474), he faces -X)
FOOT = ((11266, -481, 166), (11352, -395, 207.5))        # whole drum: shell, heads, hoops, lugs
STAND = ((11300, -448, 140), (11340, -405, 168.5))        # its stand legs (moved, not scaled)
ROD = ((11289, -482, 140), (11299, -460, 230))            # a thin rod of the tom holder that passes the snare's edge: keep
DIR = "/Game/BeatBreaker/Props/KaneDrums/Fix1212"
# (2026-12-12 v4, user: "작은 물체가 공중에 떠있어" / "의자에 앉아있는 모습이 아닌거 같아")
# Kane sat on KaneDrums_ThroneTop, a bare cylinder (no legs: a disc floating in the air before he sits down), while
# the kit's own throne (seat in _02, legs in _11) stood 38 cm to his right. Move that throne under him (centre of the
# old disc) and make it 11 cm taller (seat top 191 -> 202, where he sits); the disc is hidden.
SEAT = ((11336, -540, 179), (11389, -487, 192.5))         # seat cushion pieces (whole piece inside)
LEGS = ((11337, -545, 146), (11384, -487, 183.5))         # its legs / column (the pedal next to it starts at x 11305)
THRONE_D = unreal.Vector(11366.0 - 11365.5, -475.0 - (-513.5), 0.0)
SEAT_UP = 11.0
FLOOR = 148.0
LEG_K = (182.0 + SEAT_UP - FLOOR) / (182.0 - FLOOR)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
MT = unreal.GeometryScript_MeshTransforms
ME = unreal.GeometryScript_MeshEdits
MQ = unreal.GeometryScript_MeshQueries


def tag_get(a, key):
    for t in a.tags:
        if str(t).startswith(key):
            return str(t)[len(key):]
    return None


def tag_set(a, key, val):
    tags = [t for t in a.tags if not str(t).startswith(key)]
    tags.append(unreal.Name(key + val))
    a.tags = tags


def within(lo, hi, box):
    (x0, y0, z0), (x1, y1, z1) = box
    return lo.x >= x0 and lo.y >= y0 and lo.z >= z0 and hi.x <= x1 and hi.y <= y1 and hi.z <= z1


def fix(label):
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
    res = unreal.GeometryScript_MeshDecomposition.split_mesh_by_components(dm, unreal.DynamicMeshPool())
    comps = [x for x in res if isinstance(x, (list, unreal.Array))][0] if isinstance(res, tuple) else res
    out = unreal.DynamicMesh()
    # drum: world' = P1 + S (world - P0)  ->  local' = S local + local'(0)
    t0 = T.translation
    drum_xf = unreal.Transform(location=inv.transform_location(P1 + (t0 - P0) * S), rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(S, S, S))
    d = P1 - P0
    stand_xf = unreal.Transform(location=inv.transform_location(t0 + unreal.Vector(d.x, d.y, 0.0)), rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(1, 1, 1))
    nd = ns = nt = 0
    for c in comps:
        bb = MQ.get_mesh_bounding_box(c)
        p, q = T.transform_location(bb.min), T.transform_location(bb.max)
        lo = unreal.Vector(min(p.x, q.x), min(p.y, q.y), min(p.z, q.z))
        hi = unreal.Vector(max(p.x, q.x), max(p.y, q.y), max(p.z, q.z))
        if within(lo, hi, ROD):
            pass
        elif within(lo, hi, FOOT):
            MT.transform_mesh(c, drum_xf); nd += 1
        elif within(lo, hi, STAND):
            MT.transform_mesh(c, stand_xf); ns += 1
        elif within(lo, hi, SEAT) or within(lo, hi, LEGS):
            # throne: in world space, then back to the mesh's local space
            MT.transform_mesh(c, T)
            if within(lo, hi, SEAT):
                MT.translate_mesh(c, THRONE_D + unreal.Vector(0, 0, SEAT_UP))
            else:
                MT.scale_mesh(c, unreal.Vector(1, 1, LEG_K), unreal.Vector(0, 0, FLOOR), True)
                MT.translate_mesh(c, THRONE_D)
            MT.transform_mesh(c, inv)
            nt += 1
        ME.append_mesh(out, c, unreal.Transform())
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in [("enable_nanite", src.get_editor_property("nanite_settings").enabled), ("enable_collision", True),
                 ("enable_recompute_normals", False), ("enable_recompute_tangents", False)]:
        try:
            opts.set_editor_property(k, v)
        except Exception as e:
            print("opt", k, e)
    # a new asset name each run (deleting the mesh the level still uses crashed the editor once)
    base = DIR + "/" + src.get_name() + "_S1212"
    path, i = base, 1
    while unreal.EditorAssetLibrary.does_asset_exist(path):
        i += 1
        path = "%s_v%d" % (base, i)
    sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(out, path, opts)
    sm.set_editor_property("static_materials", src.get_editor_property("static_materials"))
    bs, sbs = sm.get_editor_property("body_setup"), src.get_editor_property("body_setup")
    if bs and sbs:
        bs.set_editor_property("collision_trace_flag", sbs.get_editor_property("collision_trace_flag"))
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
    comp.set_static_mesh(sm)
    print("  %s -> %s: %d pieces, snare %d scaled+moved, stand %d moved, throne %d, tris %d -> %d" % (label, sm.get_name(), len(comps), nd, ns, nt, n0, out.get_triangle_count()))


for lab in ("KaneDrums_02", "KaneDrums_07", "KaneDrums_11"):
    fix(lab)

# a stand post from the old stand top up to the new snare bottom
POST = "KaneDrums_SnarePost"
if POST in A:
    eas.destroy_actor(A[POST])
bottom = P1.z - 33.0 * S
post = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(P1.x, P1.y, (166.0 + bottom) * 0.5), unreal.Rotator(0, 0, 0))
post.set_actor_label(POST)
post.set_folder_path(A["KaneDrums_02"].get_folder_path())
pc = post.static_mesh_component
pc.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cylinder"))
pc.set_material(0, unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/Materials/Graphite___powder_coated_steel"))
post.set_actor_scale3d(unreal.Vector(0.025, 0.025, (bottom - 166.0) / 100.0))
post.set_actor_enable_collision(False)
# the old bare seat disc
top = A.get("KaneDrums_ThroneTop")
if top:
    top.set_actor_hidden_in_game(True)
    top.set_is_temporarily_hidden_in_editor(True)
    top.set_actor_enable_collision(False)
    top.tags = [t for t in top.tags if str(t) != "bbhidden1212"] + [unreal.Name("bbhidden1212")]
les.save_current_level()
print("snare head now at", P1, "bottom", bottom)
# [AI] 끝
