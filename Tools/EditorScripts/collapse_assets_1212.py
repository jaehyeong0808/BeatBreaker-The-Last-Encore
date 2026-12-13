import unreal, math
# (2026-12-12) Assets for the accident flashback (the stage collapse - user: "무너진다고 했는데 무너지는 장면이 없다"):
#   SM_FX_Truss300   300 cm box truss (30 cm, 4 chords + zigzag on every face + end plates), along +X from the origin
#   SM_FX_ParBody / SM_FX_ParLens   hanging stage light (body points down from the clamp at the origin), lens = emissive
#   MI_FX_Lens, MI_FX_Spark, MI_FX_Black, MI_FX_ExitGreen   emissive colours
#   SW_FX_*          Kenney "Impact Sounds" (CC0, already credited): metal / plate crashes, small debris
# Re-runnable (keeps assets that exist; delete one to rebuild it - never while a level uses it).
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
DIR = "/Game/BeatBreaker/Story/Collapse1212"
GP = unreal.GeometryScript_Primitives
EMIS = unreal.load_asset("/Game/BeatBreaker/Materials/M_BB_EmissiveColor")
ALU = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/Materials/Brushed_aluminium")
STEEL = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/Materials/Graphite___powder_coated_steel")


def emissive_mi(name, rgb):
    path = DIR + "/" + name
    mi = unreal.load_asset(path)
    if mi is None:
        mi = at.create_asset(name, DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, EMIS)
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*rgb))
    eal.save_loaded_asset(mi)
    return mi


emissive_mi("MI_FX_Lens", (9.0, 6.5, 3.5, 1.0))
emissive_mi("MI_FX_Spark", (14.0, 5.0, 0.9, 1.0))
emissive_mi("MI_FX_Black", (0.0, 0.0, 0.0, 1.0))
emissive_mi("MI_FX_ExitGreen", (0.25, 7.0, 0.9, 1.0))
emissive_mi("MI_FX_BeaconRed", (3.2, 0.04, 0.015, 1.0))
emissive_mi("MI_FX_Dark", (0.004, 0.004, 0.005, 1.0))
emissive_mi("MI_FX_BeaconDim", (0.7, 0.012, 0.006, 1.0))


def rot_z_to(d):
    """rotator turning +Z into direction d"""
    return unreal.MathLibrary.make_rot_from_z(d)


def cyl(dm, p, q, r, steps=8):
    P, Q = unreal.Vector(*p), unreal.Vector(*q)
    d = Q - P
    h = d.length()
    tr = unreal.Transform(P, rot_z_to(d * (1.0 / h)), unreal.Vector(1, 1, 1))
    GP.append_cylinder(dm, unreal.GeometryScriptPrimitiveOptions(), tr, r, h, steps, 0, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)


def box(dm, c, size, rot=None):
    tr = unreal.Transform(unreal.Vector(*c), rot or unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1))
    GP.append_box(dm, unreal.GeometryScriptPrimitiveOptions(), tr, size[0], size[1], size[2], 0, 0, 0, unreal.GeometryScriptPrimitiveOriginMode.CENTER)


def save_mesh(name, dm, mat):
    path = DIR + "/" + name
    if eal.does_asset_exist(path):
        print("keep", path)
        return unreal.load_asset(path)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in [("enable_nanite", False), ("enable_collision", False), ("enable_recompute_normals", False), ("enable_recompute_tangents", True)]:
        try:
            opts.set_editor_property(k, v)
        except Exception:
            pass
    sm, out = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    sm.set_material(0, mat)
    eal.save_loaded_asset(sm)
    print("made", path, out)
    return sm


# ---- truss: 300 x 30 x 30, origin at the centre of one end
dm = unreal.DynamicMesh()
L, H = 300.0, 13.0
for sy in (-1, 1):
    for sz in (-1, 1):
        cyl(dm, (0, sy * H, sz * H), (L, sy * H, sz * H), 2.4, 10)
N = 10
faces = [((-1, -1), (-1, 1)), ((1, -1), (1, 1)), ((-1, -1), (1, -1)), ((-1, 1), (1, 1))]
for a, b in faces:
    for i in range(N):
        x0, x1 = L * i / N, L * (i + 1) / N
        p, q = (a, b) if i % 2 == 0 else (b, a)
        cyl(dm, (x0, p[0] * H, p[1] * H), (x1, q[0] * H, q[1] * H), 1.2, 6)
    for i in range(N + 1):
        x = L * i / N
        cyl(dm, (x, a[0] * H, a[1] * H), (x + 0.01, b[0] * H, b[1] * H), 1.0, 6) if False else None
for x in (1.5, L - 1.5):
    box(dm, (x, 0, 0), (3.0, 32.0, 32.0))
save_mesh("SM_FX_Truss300", dm, ALU)

# ---- par can: clamp at the origin, yoke, body pointing down (-Z), lens at the bottom
dm = unreal.DynamicMesh()
box(dm, (0, 0, -3), (8, 8, 6))                     # clamp
box(dm, (0, 0, -9), (4, 30, 3))                    # yoke top
box(dm, (0, 14, -20), (4, 3, 22))                  # yoke arms
box(dm, (0, -14, -20), (4, 3, 22))
cyl(dm, (0, 0, -6), (0, 0, -36), 12.0, 14)         # body (axis down)
cyl(dm, (0, 0, -36), (0, 0, -40), 13.5, 14)        # front rim
save_mesh("SM_FX_ParBody", dm, STEEL)
dm = unreal.DynamicMesh()
cyl(dm, (0, 0, -39.0), (0, 0, -40.6), 11.0, 14)
save_mesh("SM_FX_ParLens", dm, unreal.load_asset(DIR + "/MI_FX_Lens"))

# ---- (v2, user: "마이크 형태가 아니던데 ... 마이크 모형을 잘 만들어서") Eve's broadcast mic: a classic handheld
# dynamic vocal mic (ball grille, metal band, tapered black handle, XLR end) on a boom stand. Revolved profiles,
# real-world sizes (mic 18.5 cm long, grille 5.9 cm across). All along +Z from the origin.
def revolve(dm, prof, steps=28, z0=0.0):
    pts = [unreal.Vector2D(r, z + z0) for r, z in prof]
    GP.append_revolve_path(dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), pts,
                           unreal.GeometryScriptRevolveOptions(), steps, True)


def smooth_normals(dm):
    try:
        unreal.GeometryScript_Normals.compute_split_normals(dm, unreal.GeometryScriptSplitNormalsOptions(), unreal.GeometryScriptCalculateNormalsOptions())
    except Exception as e:
        print("normals", e)


BLACKMAT = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/Materials/Graphite___powder_coated_steel")
dm = unreal.DynamicMesh()       # handle: XLR end at z 0 -> band at 12.6
revolve(dm, [(0.0, 0.0), (0.95, 0.0), (1.0, 0.6), (1.05, 1.6), (1.12, 4.0), (1.25, 7.0), (1.42, 10.0), (1.6, 12.0), (1.75, 12.6), (0.0, 12.6)])
smooth_normals(dm)
save_mesh("SM_FX_MicHandle", dm, BLACKMAT)
dm = unreal.DynamicMesh()       # band + ball grille: 12.6 -> 18.5
revolve(dm, [(0.0, 12.6), (1.8, 12.6), (2.2, 12.8), (2.25, 13.5), (2.15, 13.8), (2.5, 14.3), (2.85, 15.2), (2.97, 16.2),
             (2.88, 17.2), (2.5, 18.0), (1.6, 18.4), (0.0, 18.5)], steps=32)
smooth_normals(dm)
save_mesh("SM_FX_MicGrille", dm, ALU)
dm = unreal.DynamicMesh()       # stand base: heavy round cast base, 32 cm across
revolve(dm, [(0.0, 0.0), (16.0, 0.0), (16.0, 0.9), (14.5, 2.2), (8.0, 3.4), (2.2, 4.4), (1.6, 6.0), (0.0, 6.0)], steps=36)
smooth_normals(dm)
save_mesh("SM_FX_MicStandBase", dm, BLACKMAT)
dm = unreal.DynamicMesh()       # clip: a short U-shaped holder (open ring) around the handle, +Z = along the mic
revolve(dm, [(1.25, 0.0), (1.9, 0.0), (1.9, 3.2), (1.25, 3.2)], steps=24)
box(dm, (0, -2.4, 1.6), (1.4, 2.2, 1.4))         # swivel lug
smooth_normals(dm)
save_mesh("SM_FX_MicClip", dm, BLACKMAT)

# ---- sounds (Kenney Impact Sounds, CC0)
SRC = "C:/UE/BeatBreaker_1210_test/Asset_Test/Tools/Reference/BeatBreaker_효과음/Kenney_ImpactSounds_20261206/unzipped/Audio/"
WANT = {"SW_FX_MetalHeavy_0": "impactMetal_heavy_000", "SW_FX_MetalHeavy_1": "impactMetal_heavy_002",
        "SW_FX_PlateHeavy_0": "impactPlate_heavy_001", "SW_FX_PlateHeavy_1": "impactPlate_heavy_003",
        "SW_FX_MetalMed_0": "impactMetal_medium_001", "SW_FX_Debris_0": "impactMining_002"}
tasks = []
for name, src in WANT.items():
    if eal.does_asset_exist(DIR + "/" + name):
        continue
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", SRC + src + ".ogg")
    t.set_editor_property("destination_path", DIR)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
if tasks:
    at.import_asset_tasks(tasks)
for name in WANT:
    a = unreal.load_asset(DIR + "/" + name)
    print("sound", name, a.get_name() if a else None, ("%.2fs" % a.get_editor_property("duration")) if a else "")
