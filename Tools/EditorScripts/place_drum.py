# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
EXCLUDE = {"Cylinder_012", "Cylinder_001", "Cylinder_016", "Cylinder_013", "Cylinder_023", "Cylinder_037", "Cylinder_003", "Cylinder_014",
           "Cylinder_007", "Cylinder_020", "Cube_015", "Circle_016", "Cylinder_017", "Cube_005", "Circle_010"}
meshes = [(str(a.asset_name), str(a.package_name)) for a in reg.get_assets_by_path("/Game/DrumKit", recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh"]
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
riser = None
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).startswith("D/Props/KainDrum/Kit") or (isinstance(a, unreal.TextRenderActor) and str(a.get_folder_path()) == "D/Props/KainDrum"):
        eas.destroy_actor(a)
    elif a.get_actor_label() == "DrumRiser_Kain":
        riser = a
ro, re = riser.get_actor_bounds(False)
top = ro.z + re.z
YAW = -90.0
acts = []
for n, p in meshes:
    if n in EXCLUDE:
        continue
    act = eas.spawn_actor_from_object(unreal.EditorAssetLibrary.load_asset(p), unreal.Vector(ro.x, ro.y, top), unreal.Rotator(roll=0.0, pitch=0.0, yaw=YAW))
    act.set_folder_path("D/Props/KainDrum/Kit")
    act.set_actor_label("DrumKit_" + n)
    acts.append(act)
mn = [1e9, 1e9, 1e9]
mx = [-1e9, -1e9, -1e9]
for a in acts:
    o, e = a.get_actor_bounds(False)
    for i, (c, x) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
        mn[i] = min(mn[i], c - x)
        mx[i] = max(mx[i], c + x)
dx = ro.x - (mn[0] + mx[0]) / 2
dy = ro.y - (mn[1] + mx[1]) / 2
dz = top - mn[2]
for a in acts:
    l = a.get_actor_location()
    a.set_actor_location(unreal.Vector(l.x + dx, l.y + dy, l.z + dz), False, False)
print("placed", len(acts), "parts; kit size %.0f x %.0f x %.0f" % (mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]), "riser top", top)
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
# [AI] 끝
