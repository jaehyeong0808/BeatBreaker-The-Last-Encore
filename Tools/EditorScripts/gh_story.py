# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {}
for root in ["/Game/Scene_Warehouse", "/Game/Deko_MatrixDemo/Apartment", "/Game/Sci_Fi_Light"]:
    for a in reg.get_assets_by_path(root, recursive=True):
        if str(a.asset_class_path.asset_name) == "StaticMesh":
            idx[str(a.asset_name)] = str(a.package_name) + "." + str(a.asset_name)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).startswith("BB/Story"):
        eas.destroy_actor(a)
def place(name, cx, cy, yaw, z, folder, label=None, scale=None, pitch=0.0):
    act = eas.spawn_actor_from_object(unreal.EditorAssetLibrary.load_asset(idx[name]), unreal.Vector(cx, cy, 3000), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    o, e = act.get_actor_bounds(False)
    l = act.get_actor_location()
    act.set_actor_location(unreal.Vector(l.x + cx - o.x, l.y + cy - o.y, l.z + z - (o.z - e.z)), False, False)
    act.set_folder_path(folder)
    if label:
        act.set_actor_label(label)
    return act
place("SM_Ind_Aba_Box_Dusty_Metal_Pristine_01", 9200, -975, 5.0, 90.0, "BB/Story/G_Spine", "G_KainDrumCase", (0.8, 0.5, 0.6))
for k, n in enumerate(("SM_BooksPamphlets_D01_N1", "SM_BooksPamphlets_G01_N1", "SM_BooksPamphlets_L01_N1")):
    place(n, 9330 + k * 40, -1120 + k * 20, 30.0 * k, 90.0, "BB/Story/G_Spine", "G_EveSheetMusic_%d" % k)
p = eas.spawn_actor_from_object(unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Plane.Plane"), unreal.Vector(9420, -937, 230), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
p.set_actor_rotation(unreal.MathLibrary.make_rot_from_xy(unreal.Vector(-1, 0, 0), unreal.Vector(0, 0, -1)), False)
p.set_actor_scale3d(unreal.Vector(0.8, 1.2, 1.0))
p.static_mesh_component.set_material(0, unreal.EditorAssetLibrary.load_asset("/Game/BeatBreaker/Posters/M_Poster_ECHO_Scribble"))
p.static_mesh_component.set_collision_profile_name("NoCollision")
p.set_actor_label("G_OldPoster")
p.set_folder_path("BB/Story/G_Spine")
tr = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(9960, -640, 245), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
c = tr.get_component_by_class(unreal.TextRenderComponent)
c.set_text("RION - ACCESS SUSPENDED")
c.set_world_size(9.0)
c.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
c.set_text_render_color(unreal.Color(r=255, g=70, b=60, a=255))
tr.set_actor_label("H_BadgeReader_Text")
tr.set_folder_path("BB/Story/H_ArchiveFront")
tr2 = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(9960, -640, 300), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
c2 = tr2.get_component_by_class(unreal.TextRenderComponent)
c2.set_text("POWER RESTORED")
c2.set_world_size(9.0)
c2.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
c2.set_text_render_color(unreal.Color(r=90, g=255, b=140, a=255))
tr2.set_actor_label("H_PowerRestored_Text")
tr2.set_folder_path("BB/Story/H_ArchiveFront")
lt = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(9960, -700, 270))
lc = lt.get_component_by_class(unreal.PointLightComponent)
lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
lc.set_editor_property("intensity", 6.0)
lc.set_editor_property("light_color", unreal.Color(r=255, g=80, b=60, a=255))
lc.set_editor_property("attenuation_radius", 250.0)
lt.set_actor_label("H_BadgeReader_Glow")
lt.set_folder_path("BB/Story/H_ArchiveFront")
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
print("story props placed")
# [AI] 끝
