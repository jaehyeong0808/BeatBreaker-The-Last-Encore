import unreal, os, math
# 2026-12-06 (30장): posters on the boarded-up spaces of the entrance (L_A) + over the ad kiosk, each with its own
# inspect spot: F -> the camera zooms to the poster (whole poster above the subtitles), lines, back to Leon
# (same as Spot_PosterECHO, 29장: FBBLine.Shot + bHidePlayer). Textures from entrance_posters.ps1 (Tools\EntranceTex).
# Re-runnable (finds or creates everything). Map backup: Saved\Backup_20261206_entrance_posters.
DST = "/Game/BeatBreaker/Posters/Entrance"
SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Tools", "EntranceTex")
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
NAMES = ["T_Poster_HallClosed", "T_Poster_LastEncoreCancelled", "T_Poster_WaitingEve", "T_Poster_KainHiatus", "T_Poster_RefundClosed", "T_Kiosk_Front", "T_Kiosk_Back"]
tasks = []
for n in NAMES:
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", os.path.join(SRC, n + ".png"))
    t.set_editor_property("destination_path", DST)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
at.import_asset_tasks(tasks)
PARENT = unreal.load_asset("/Game/BeatBreaker/Lobby/M_BB_PrintLit")


def mi(tex_name, glow):
    name = "MI_" + tex_name[2:]
    path = DST + "/" + name
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else at.create_asset(name, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(m, PARENT)
    mel.set_material_instance_texture_parameter_value(m, "Tex", unreal.load_asset(DST + "/" + tex_name))
    mel.set_material_instance_scalar_parameter_value(m, "Glow", glow)
    eal.save_loaded_asset(m, False)
    return m


les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
echo = acts["Poster_ECHO"]
plane = unreal.load_asset("/Engine/BasicShapes/Plane.Plane")
FOV, TOP, BOTTOM, BLEND = 55.0, 0.05, 0.79, 1.1
HALF_V = math.atan(math.tan(math.radians(FOV * 0.5)) * 9.0 / 16.0)


def find_or_spawn(label, cls_or_obj, loc, rot, folder):
    a = acts.get(label)
    if not a:
        a = eas.spawn_actor_from_object(cls_or_obj, loc, rot) if not isinstance(cls_or_obj, type) else eas.spawn_actor_from_class(cls_or_obj, loc, rot)
        a.set_actor_label(label)
        acts[label] = a
    a.set_actor_location(loc, False, False)
    a.set_actor_rotation(rot, False)
    a.set_folder_path(folder)
    return a


def close_cam(label, centre, half_h, look_dir):
    """Camera that shows a 2*half_h tall target between TOP and BOTTOM of the screen. look_dir = unit vector camera -> target (XY)."""
    frame_h = 2.0 * half_h / (BOTTOM - TOP)
    dist = frame_h * 0.5 / math.tan(HALF_V)
    shift = ((TOP + BOTTOM) * 0.5 - 0.5) * frame_h
    look = unreal.Vector(centre.x, centre.y, centre.z + shift)
    pos = unreal.Vector(centre.x - look_dir[0] * dist, centre.y - look_dir[1] * dist, centre.z + shift)
    cam = find_or_spawn(label, unreal.CameraActor, pos, unreal.MathLibrary.find_look_at_rotation(pos, look), "A/Props/Entrance/Inspect")
    cc = cam.get_component_by_class(unreal.CameraComponent)
    cc.set_editor_property("field_of_view", FOV)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return cam


def spot(label, loc, prompt, cam, lines):
    s = find_or_spawn(label, unreal.BBInteractSpot, loc, unreal.Rotator(0, 0, 0), "A/Props/Entrance/Inspect")
    s.set_editor_property("prompt_text", prompt)
    s.set_editor_property("trigger_extent", unreal.Vector(120, 100, 120))
    s.set_editor_property("lock_player", True)
    s.set_editor_property("once", True)
    arr = []
    for i, (speaker, text) in enumerate(lines):
        l = unreal.BBLine()
        l.set_editor_property("speaker", speaker)
        l.set_editor_property("text", text)
        l.set_editor_property("shot", cam)
        l.set_editor_property("shot_blend", BLEND if i == 0 else 0.0)
        l.set_editor_property("hide_player", True)
        if i == 0:
            l.set_editor_property("duration", 5.0)
        arr.append(l)
    s.set_editor_property("lines", arr)
    return s


# ---- posters on the plywood boards (the boards face -X like Poster_ECHO; same plane size 130 x 195) ----
BOARDS = [
    ("SM_PlywoodBoards_A01_N2", "Poster_HallClosed", "T_Poster_HallClosed", 0.05, [
        ("", "루미나시가 붙인 폐쇄 공고. '안전 진단이 끝날 때까지 무기한 폐쇄.'"),
        ("리온", "진단은… 아직도 안 끝났나 보네.")]),
    ("SM_PlywoodBoards_A01_N3", "Poster_LastEncoreCancelled", "T_Poster_LastEncoreCancelled", 0.08, [
        ("", "LAST ENCORE 포스터 위로 '공연 취소' 띠가 비스듬히 붙어 있다."),
        ("리온", "그날 객석은 끝까지 꽉 차 있었는데.")]),
    ("SM_PlywoodBoards_A01_N1", "Poster_WaitingEve", "T_Poster_WaitingEve", 0.06, [
        ("", "팬들이 손으로 만든 포스터. '이브를 기다려요. 그날 이후로 아무도 언니를 못 봤대요.'"),
        ("리온", "…이브, 지금 어디 있는 거야.")]),
    # N4 sits behind the Scaffolding (its bars cross the poster) and F01_N3 has no floor in front of it,
    # so Kain goes on the board at the south end of the street, F01_N2 (faces +Y, toward the street)
    ("SM_PlywoodBoards_F01_N2", "Poster_KainHiatus", "T_Poster_KainHiatus", 0.35, [
        ("", "찢긴 음악 잡지 광고. 'ECHO 드러머 케인, 무기한 활동 중단.'"),
        ("리온", "케인도… 그날 이후로 스틱을 놓았구나.")]),
]
made = []
for board_label, label, tex, glow, lines in BOARDS:
    b = acts[board_label]
    o, e = b.get_actor_bounds(False)
    z = echo.get_actor_location().z
    if e.x < e.y:   # thin in X: board faces -X (toward the plaza), like Poster_ECHO
        loc, rot, look = unreal.Vector(o.x - e.x - 1.5, o.y, z), echo.get_actor_rotation(), (1.0, 0.0)
        spot_loc = unreal.Vector(4485, o.y, 156)
    else:           # thin in Y: board faces the street (toward y = 0) -> Poster_ECHO's rotation turned about world Z
        sy = -1.0 if o.y > 0 else 1.0
        loc = unreal.Vector(o.x, o.y + sy * (e.y + 1.5), z)
        rot = unreal.MathLibrary.compose_rotators(echo.get_actor_rotation(), unreal.Rotator(0, 0, -90 * sy))
        look = (0.0, -sy)
        spot_loc = unreal.Vector(o.x, o.y + sy * (e.y + 190), 156)
    p = find_or_spawn(label, plane, loc, rot, "A/Props/Entrance")
    p.set_actor_scale3d(echo.get_actor_scale3d())
    smc = p.get_component_by_class(unreal.StaticMeshComponent)
    smc.set_material(0, mi(tex, glow))
    smc.set_collision_profile_name("NoCollision")
    po, pe = p.get_actor_bounds(False)
    cam = close_cam("Cam_" + label, po, pe.z, look)
    s = spot("Spot_" + label, spot_loc, "포스터 조사하기", cam, lines)
    made.append((label, po, cam.get_actor_location(), s.get_actor_location()))

# ---- ad kiosk: its two ad materials replaced by poster atlases (front = the side that opens toward the plaza) ----
k = acts["SM_StandingSignAd_A01_N1"]
ksmc = k.get_component_by_class(unreal.StaticMeshComponent)
ksmc.set_material(1, mi("T_Kiosk_Back", 0.06))
ksmc.set_material(2, mi("T_Kiosk_Front", 0.06))
# The kiosk is an L (arms along local +X and -Y from the hinge); the inside of the L faces local (+1, -1).
yaw = math.radians(k.get_actor_rotation().yaw)
s3 = k.get_actor_scale3d().x


def kw(lx, ly):
    return (k.get_actor_location().x + (lx * math.cos(yaw) - ly * math.sin(yaw)) * s3,
            k.get_actor_location().y + (lx * math.sin(yaw) + ly * math.cos(yaw)) * s3)


cx, cy = kw(62.0, -62.0)
inside = (math.cos(yaw) * 0.7071 + math.sin(yaw) * 0.7071, math.sin(yaw) * 0.7071 - math.cos(yaw) * 0.7071)   # local (+1,-1)/sqrt2
kcentre = unreal.Vector(cx, cy, 185.0)
kcam = close_cam("Cam_KioskFront", kcentre, 125.0, (-inside[0], -inside[1]))
klines = [("", "광고판의 광고는 다 뜯겨 나가고, 긁힌 공연 포스터와 환불 마감 안내문만 남아 있다."),
          ("리온", "환불도 끝났고… 다들 조금씩 잊어 가는구나.")]
ks = spot("Spot_KioskFront", unreal.Vector(cx + inside[0] * 250, cy + inside[1] * 250, 156), "광고판 살펴보기", kcam, klines)
made.append(("Kiosk", kcentre, kcam.get_actor_location(), ks.get_actor_location()))
for m in made:
    print("%-28s target (%.0f,%.0f,%.0f) cam (%.0f,%.0f,%.0f) spot (%.0f,%.0f)" % (m[0], m[1].x, m[1].y, m[1].z, m[2].x, m[2].y, m[2].z, m[3].x, m[3].y))
print("kiosk inside dir (%.2f, %.2f)" % inside)
print("saved", les.save_current_level())
