import unreal, math
# 2026-12-06 (31장): the four corner lots of the entrance crossroads (L_A) were holes in the Street mesh
# (blue = sky seen through, no collision -> Leon fell). Each lot gets a dirt floor (collision), a chain-link
# construction fence on the sides the player can reach, and construction leftovers inside.
# Re-runnable: deletes everything labelled Lot_* first. Map backup: Saved\Backup_20261206_entrance_lots.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Lot_"):
        eas.destroy_actor(a)
FOLDER = "A/Props/Lots"
FLOOR_TOP = 8.0          # asphalt is z 0, the sidewalk ring z 13

# ---- dirt material (own instance, tiled for a 13 m box) ----
MI_PATH = "/Game/BeatBreaker/Materials/MI_BB_LotDirt"
if eal.does_asset_exist(MI_PATH):
    dirt = unreal.load_asset(MI_PATH)
else:
    dirt = at.create_asset("MI_BB_LotDirt", "/Game/BeatBreaker/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
mel.set_material_instance_parent(dirt, unreal.load_asset("/Game/Factory_Pack_V1/Materials/M_Dirt_1"))
src = unreal.load_asset("/Game/Factory_Pack_V1/Materials/Instance/MI_Dirt_1_Inst")
for p in mel.get_scalar_parameter_names(src):
    mel.set_material_instance_scalar_parameter_value(dirt, p, mel.get_material_instance_scalar_parameter_value(src, p))
mel.set_material_instance_scalar_parameter_value(dirt, "UV Multi", 9.0)
mel.set_material_instance_scalar_parameter_value(dirt, "Displacement Strength", 0.0)
eal.save_loaded_asset(dirt, False)

CUBE = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
FENCE = unreal.load_asset("/Game/Deko_MatrixDemo/City/Meshes/SM_Fence_ChainLink_A01_N1")


def put(label, mesh, x, y, yaw=0.0, scale=1.0, z=None, collide=True):
    """Static mesh standing on the lot floor (or at z)."""
    a = eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, 0), unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    s = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    a.set_actor_scale3d(unreal.Vector(*s))
    b = mesh.get_bounding_box()
    zz = (FLOOR_TOP - b.min.z * s[2]) if z is None else z
    a.set_actor_location(unreal.Vector(x, y, zz), False, False)
    smc = a.get_component_by_class(unreal.StaticMeshComponent)
    if not collide:
        smc.set_collision_profile_name("NoCollision")
    return a


def floor(label, x0, x1, y0, y1):
    a = put(label, CUBE, (x0 + x1) * 0.5, (y0 + y1) * 0.5, 0, ((x1 - x0) / 100.0, (y1 - y0) / 100.0, 0.2), z=FLOOR_TOP - 10.0)
    smc = a.get_component_by_class(unreal.StaticMeshComponent)
    smc.set_material(0, dirt)
    smc.set_collision_profile_name("BlockAll")
    return a


FB = FENCE.get_bounding_box()
FLEN = FB.max.x - FB.min.x


def fence(label, p0, p1):
    """Chain-link fence from p0 to p1 (XY), panels ~1.3x like the ones already on the map."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    n = max(1, int(math.ceil(L / (FLEN * 1.3))))
    sx = L / n / FLEN
    ux, uy = dx / L, dy / L
    yaw = math.degrees(math.atan2(dy, dx))
    out = []
    for i in range(n):
        sx0 = p0[0] + ux * (i * L / n) - ux * FB.min.x * sx
        sy0 = p0[1] + uy * (i * L / n) - uy * FB.min.x * sx
        out.append(put("%s_%d" % (label, i), FENCE, sx0, sy0, yaw, (sx, 1.3, 1.3), z=13.0))
    return out


# ---- lots (holes measured with _lot_edges.py: x -625..675 / 3400..4700, |y| 1375..2675) ----
floor("Lot_Floor_NW", -630, 680, 1370, 2680)
floor("Lot_Floor_SW", -630, 680, -2680, -1370)
floor("Lot_Floor_NE", 3395, 4705, 1370, 2680)
floor("Lot_Floor_SE", 3395, 4705, -2680, -1370)

# west lots: open to the plaza (|y| = 1375, between the old fence at x -383 and the street) and to the street (x = 675)
fence("Lot_Fence_NW_A", (-383, 1375), (675, 1375))
fence("Lot_Fence_NW_B", (675, 1375), (675, 2175))        # the shipping container (y 2182..2498) closes the gap
fence("Lot_Fence_NW_C", (675, 2505), (675, 2675))
fence("Lot_Fence_SW_A", (-383, -1375), (675, -1375))
fence("Lot_Fence_SW_B", (675, -1375), (675, -2470))       # meets the existing fence at y -2470
# east lots: the poster boards / scaffolding sit on the |y| 1375..1650 strip, so the fence stands 2.75 m in
# (keeps the poster close-up cameras clear); the strip is dirt floor you can walk on.
fence("Lot_Fence_NE_A", (3400, 1650), (4690, 1650))
fence("Lot_Fence_NE_B", (3400, 1650), (3400, 2675))
fence("Lot_Fence_SE_A", (3400, -1650), (4690, -1650))
fence("Lot_Fence_SE_B", (3400, -1650), (3400, -2470))

# ---- construction leftovers (behind the fences) ----
M = lambda p: unreal.load_asset(p)
CONT_B = M("/Game/Deko_MatrixDemo/City/Meshes/SM_ShippingContainer_B01_N1")
CONT_C = M("/Game/Deko_MatrixDemo/City/Meshes/SM_ShippingContainer_C01_N1")
PAL_A = M("/Game/Deko_MatrixDemo/City/Meshes/SM_WoodenPallet_A01_N1")
PAL_C = M("/Game/Deko_MatrixDemo/City/Meshes/SM_WoodenPallet_C01_N1")
BARREL1 = M("/Game/Factory_Pack_V1/Meshes/SM_barrel_1")
BARREL2 = M("/Game/Factory_Pack_V1/Meshes/SM_barrel_2")
BOX = M("/Game/Factory_Pack_V1/Meshes/SM_box")
RUB1 = M("/Game/AbandonedPowerPlant/Assets/Rubble/SM_Rubble_01")
RUB3 = M("/Game/AbandonedPowerPlant/Assets/Rubble/SM_Rubble_03")
PLY = M("/Game/Deko_MatrixDemo/City/Meshes/SM_PlywoodBoards_B01_N1")
BAR = M("/Game/Factory_Pack_V1/Meshes/SM_barrier")

# NE (x 3400..4690, y 1650..2675)
put("Lot_NE_Container", CONT_B, 4180, 2330, 0, 1.3)
put("Lot_NE_Pallet0", PAL_A, 3640, 1900, 15, 1.3)
put("Lot_NE_Pallet1", PAL_A, 3650, 1905, 25, 1.3, z=FLOOR_TOP + 20)
put("Lot_NE_Barrel0", BARREL1, 3620, 2420, 0)
put("Lot_NE_Barrel1", BARREL2, 3740, 2470, 40)
put("Lot_NE_Rubble", RUB3, 3980, 1960, 20, 0.7, collide=False)
# SE (x 3400..4690, y -2470..-1650)
put("Lot_SE_Rubble", RUB1, 3780, -2050, 30, 1.2, collide=False)
put("Lot_SE_Box0", BOX, 4330, -1900, 10)
put("Lot_SE_Box1", BOX, 4330, -2045, -5)
put("Lot_SE_Box2", BOX, 4330, -1975, 20, 1.0, z=FLOOR_TOP + 121)
put("Lot_SE_Pallet", PAL_C, 3650, -2250, 70, 1.3)
put("Lot_SE_Barrel", BARREL1, 4020, -2300, 0)
put("Lot_SE_Plywood", PLY, 3980, -1760, 0, 1.0)
# NW (x -383..675, y 1375..2675; the old container is at x -19..775, y 2182..2498)
put("Lot_NW_Pallet0", PAL_A, 60, 1700, -10, 1.3)
put("Lot_NW_Pallet1", PAL_A, 70, 1690, 5, 1.3, z=FLOOR_TOP + 20)
put("Lot_NW_Barrel0", BARREL2, 480, 1640, 0)
put("Lot_NW_Barrel1", BARREL1, 560, 1730, 30)
put("Lot_NW_Rubble", RUB3, 250, 1950, -15, 0.6, collide=False)
# SW (x -383..675, y -2470..-1375)
put("Lot_SW_Container", CONT_C, 120, -1960, 90, 1.3)
put("Lot_SW_Pallet", PAL_C, 520, -1640, 0, 1.3)
put("Lot_SW_Barrel", BARREL2, 530, -2280, 0)
put("Lot_SW_Barrier", BAR, 420, -1500, 0)

n = len([a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Lot_")])
print("lot actors", n, "fence panel length", round(FLEN * 1.3))
print("saved", les.save_current_level())
