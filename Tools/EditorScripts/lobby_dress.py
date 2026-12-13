# BeatBreaker lobby dressing (2026-12-04), L_B_Lobby. Re-runnable: rebuilds the "B/Lobby5" outliner folder.
# Story: the hall closed the night of the LAST ENCORE accident and nobody cleaned up. Box office "CLOSED", cancellation
# notice, LAST ENCORE posters (SOLD OUT), dusty merch table, and a fans' memorial (flowers, candles, sticky notes) near the
# hall doors with an optional investigate spot (Leon reads "리온 왜 그랬어").
# (Do not write the script file extension in these comments: remote execution then treats the text as a file path.)
import unreal, os, math

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
FOLDER = "B/Lobby5"
V = unreal.Vector
R = lambda yaw=0.0, pitch=0.0, roll=0.0: unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)
TEX_DIR = "/Game/BeatBreaker/Lobby"

les.set_current_level_by_name("L_B_Lobby")
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)

# ---------- textures + material ----------
src = os.path.join(unreal.Paths.project_dir(), "Tools", "LobbyTex")
tasks = []
for n in ("T_Poster_LastEncore", "T_Notice_Closed", "T_Memorial_Notes", "T_Sign_BoxOffice", "T_Merch_Board"):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(src, n + ".png")
    t.destination_path = TEX_DIR
    t.destination_name = n
    t.automated = True
    t.save = True
    t.replace_existing = True
    tasks.append(t)
at.import_asset_tasks(tasks)
tex = {n: unreal.load_asset(TEX_DIR + "/" + n) for n in ("T_Poster_LastEncore", "T_Notice_Closed", "T_Memorial_Notes", "T_Sign_BoxOffice", "T_Merch_Board")}

MP = TEX_DIR + "/M_BB_PrintLit"
if eal.does_asset_exist(MP):
    mat = unreal.load_asset(MP)
    mel.delete_all_material_expressions(mat)
else:
    mat = at.create_asset("M_BB_PrintLit", TEX_DIR, unreal.Material, unreal.MaterialFactoryNew())
mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
mat.set_editor_property("two_sided", True)
ts = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -600, 0)
ts.set_editor_property("parameter_name", "Tex")
ts.set_editor_property("texture", tex["T_Notice_Closed"])
em = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 300)
em.set_editor_property("parameter_name", "Glow")
em.set_editor_property("default_value", 0.0)
mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, 200)
rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -250, 380)
rough.set_editor_property("r", 0.85)
mel.connect_material_expressions(ts, "RGB", mul, "A")
mel.connect_material_expressions(em, "", mul, "B")
mel.connect_material_property(ts, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.connect_material_property(ts, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.recompile_material(mat)
eal.save_loaded_asset(mat)


def mi(name, t, glow=0.0):
    path = TEX_DIR + "/" + name
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else at.create_asset(name, TEX_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(m, mat)
    mel.set_material_instance_texture_parameter_value(m, "Tex", t)
    mel.set_material_instance_scalar_parameter_value(m, "Glow", glow)
    eal.save_loaded_asset(m)
    return m


MI_POSTER = mi("MI_Lobby_LastEncore", tex["T_Poster_LastEncore"], 0.06)
MI_NOTICE = mi("MI_Lobby_Notice", tex["T_Notice_Closed"], 0.02)
MI_NOTES = mi("MI_Lobby_MemorialNotes", tex["T_Memorial_Notes"], 0.03)
MI_BOX = mi("MI_Lobby_BoxOffice", tex["T_Sign_BoxOffice"], 0.35)
MI_MERCH = mi("MI_Lobby_Merch", tex["T_Merch_Board"], 0.05)

# ---------- helpers ----------
mesh_paths = {}
for p in eal.list_assets("/Game", recursive=True, include_folder=False):
    n = p.split(".")[-1]
    if n.startswith("SM_"):
        mesh_paths.setdefault(n, p)


def mesh(name):
    if name.startswith("/"):
        return unreal.load_asset(name)
    return unreal.load_asset(mesh_paths[name])


def spawn(cls, label, loc, rot=None):
    a = eas.spawn_actor_from_class(cls, loc, rot or R())
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def prop(label, m, loc, yaw=0.0, scale=1.0, pitch=0.0, roll=0.0, mat_=None):
    a = spawn(unreal.StaticMeshActor, label, loc, R(yaw, pitch, roll))
    smc = a.static_mesh_component
    smc.set_static_mesh(mesh(m))
    if mat_:
        smc.set_material(0, mat_)
    a.set_actor_scale3d(V(scale, scale, scale) if isinstance(scale, float) else scale)
    return a


def print_plane(label, center, normal, width, height, m):
    """Flat print (poster/notice) facing `normal`, text upright. Engine plane = 100 x 100 in XY, +Z normal."""
    n = V(normal[0], normal[1], 0.0)
    right = V(n.y, -n.x, 0.0)  # viewer's right when looking at the print
    rot = unreal.MathLibrary.make_rot_from_zx(n, right)
    a = spawn(unreal.StaticMeshActor, label, center, rot)
    smc = a.static_mesh_component
    smc.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
    smc.set_material(0, m)
    smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a.set_actor_scale3d(V(width / 100.0, height / 100.0, 1.0))
    return a


def point_light(label, loc, rgb, cd, radius, shadows=False):
    a = spawn(unreal.PointLight, label, loc)
    lc = a.get_component_by_class(unreal.PointLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_editor_property("intensity", cd)
    lc.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    lc.set_editor_property("attenuation_radius", radius)
    lc.set_editor_property("cast_shadows", shadows)
    return a


def spot_light(label, loc, target, rgb, cd, radius, cone):
    d = target - loc
    rot = R(math.degrees(math.atan2(d.y, d.x)), math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))))
    a = spawn(unreal.SpotLight, label, loc, rot)
    lc = a.get_component_by_class(unreal.SpotLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_editor_property("intensity", cd)
    lc.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    lc.set_editor_property("attenuation_radius", radius)
    lc.set_editor_property("outer_cone_angle", cone)
    lc.set_editor_property("inner_cone_angle", cone * 0.55)
    return a


def L(speaker, text, style="PRESENT"):
    return unreal.BBLine(speaker=speaker, text=text, style=getattr(unreal.BBLineStyle, style))


WALL_N, WALL_S = 779.0, -779.0  # inner faces of the +y / -y lobby walls

# ---------- 1. box office (existing TicketCounter at x 5655, y -611) ----------
print_plane("BoxOffice_Sign", V(5655, WALL_S + 1.5, 330), (0, 1), 300, 75, MI_BOX)
point_light("BoxOffice_SignGlow", V(5655, WALL_S + 60, 330), (255, 210, 190), 6.0, 300)
print_plane("BoxOffice_Notice", V(5600, -571.5, 78), (0, 1), 42, 59, MI_NOTICE)
prop("BoxOffice_Monitor", "SM_ComputerMonitor_A01_N1", V(5720, -625, 134), 95.0)
prop("BoxOffice_Tape", "SM_OfficeTape_A01_N1", V(5560, -620, 134), 30.0)

# ---------- 2. LAST ENCORE posters + notice board ----------
print_plane("Poster_LastEncore_1", V(6045, WALL_S + 1.0, 215), (0, 1), 120, 170, MI_POSTER)
print_plane("Poster_LastEncore_2", V(6825, WALL_S + 1.0, 215), (0, 1), 120, 170, MI_POSTER)
print_plane("Poster_LastEncore_3", V(4720, 520, 215), (1, 0), 120, 170, MI_POSTER)  # by the entrance, inside
print_plane("Notice_Closed_Wall", V(4720, -470, 170), (1, 0), 60, 85, MI_NOTICE)
spot_light("Poster_Spot_1", V(6045, -560, 520), V(6045, WALL_S, 215), (200, 150, 255), 40.0, 700, 22.0)
spot_light("Poster_Spot_2", V(6825, -560, 520), V(6825, WALL_S, 215), (200, 150, 255), 30.0, 700, 22.0)
# standing ad sign that fell over near the entrance
sign = prop("Fallen_StandSign", "SM_StandingSignAd_A01_N1", V(5180, 430, 8), 60.0, 1.0, 0.0, -82.0)

# ---------- 3. merch table ----------
merch_t = prop("Merch_Table", "SM_Table_1", V(6420, -600, 0), 0.0)
for i, (dx, dy, yaw) in enumerate(((-40, -10, 12), (-5, 15, -20), (30, -20, 70), (60, 10, 5))):
    prop("Merch_CD_%d" % i, "SM_Record_CDCase_A01_N1", V(6420 + dx, -600 + dy, merch_t.get_actor_bounds(False)[0].z + merch_t.get_actor_bounds(False)[1].z + 0.5), yaw, 1.6)
print_plane("Merch_Board", V(6420, WALL_S + 1.0, 250), (0, 1), 160, 120, MI_MERCH)
prop("Merch_Box", "SM_box", V(6460, -690, 0), 18.0, 0.8)

# ---------- 4. fans' memorial by the hall doors (+y side) ----------
MX = 6790
print_plane("Memorial_Notes", V(MX, WALL_N - 1.0, 175), (0, -1), 170, 128, MI_NOTES)
for i, (dx, dy, s) in enumerate(((-70, -40, 0.9), (0, -55, 1.1), (75, -35, 0.8), (35, -95, 0.7))):
    prop("Memorial_Flowers_%d" % i, "SM_flower_pot", V(MX + dx, WALL_N + dy * 0.6, 0), i * 47.0, s * 0.32)
for i, (dx, dy) in enumerate(((-30, -110), (20, -125), (60, -100))):
    point_light("Memorial_Candle_%d" % i, V(MX + dx, WALL_N + dy, 18), (255, 150, 70), 4.0, 260)
spot_light("Memorial_Spot", V(MX - 120, 380, 520), V(MX, WALL_N, 150), (255, 200, 150), 25.0, 800, 26.0)
spot = spawn(unreal.BBInteractSpot, "Spot_Memorial", V(MX, WALL_N - 160, 100))
for k, v in dict(trigger_extent=V(130, 120, 120), prompt_text="살펴보기", once=True, lock_player=True,
                 lines=[L("", "(시든 꽃과 메모지가 벽을 덮고 있다)", "SYSTEM"),
                        L("", "다시 무대에서 보고 싶어요 · ECHO 영원히 · 이브 언니 괜찮은 거죠?", "SYSTEM"),
                        L("", "…리온 왜 그랬어", "SYSTEM"),
                        L("리온", "…다들 아직 그날을 기억하고 있구나."),
                        L("리온", "나도 몰라. 그날 무대에서 무슨 일이 있었는지.")]).items():
    spot.set_editor_property(k, v)

les.save_all_dirty_levels()
print("LOBBY5 placed", len([a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER]))
