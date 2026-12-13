# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, os
# (2026-12-13, handover 63) Eve's monitor shows the record restoring during the Eve fight (user request):
#   eve_s1 (fight starts)  -> the monitor switches to the timeline (CS07_Screen_Timeline; the reunion scene left "Safety" on it)
#   eve_s1_done / eve_s2_done / eve_s3_done -> one grey group of the timeline turns blue (overlays CS07_Restore_R1..R3,
#   the same screen 2x thicker so it covers the base screen from both sides; the last one stays for the later scenes).
# Pictures: Tools/Story_img/make_restore_marks.ps1 -> Tools/Story_img/Restore/. Re-runnable (CS07_Restore_* / Act_RestoreMark* rebuilt).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith("CS07_Restore_") or lab.startswith("Act_RestoreMark") or lab == "Act_EveMonTimeline":
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
DST = "/Game/BeatBreaker/Story/CS07"
PNG = os.path.join(unreal.Paths.project_dir(), "Tools", "Story_img", "Restore")
tasks = []
for k in (1, 2, 3):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", os.path.join(PNG, "T_CS07_Timeline_R%d" % k + os.extsep + "png"))
    t.set_editor_property("destination_path", DST)
    t.set_editor_property("destination_name", "T_CS07_Timeline_R%d" % k)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
at.import_asset_tasks(tasks)
base = A["CS07_Screen_Timeline"]
base_mi = base.static_mesh_component.get_material(0)
parent = base_mi.parent
OVER = []
for k in (1, 2, 3):
    name = "MI_CS07_Timeline_R%d" % k
    p = DST + "/" + name
    mi = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    mel.set_material_instance_texture_parameter_value(mi, "Tex", unreal.load_asset(DST + "/T_CS07_Timeline_R%d" % k))
    for sp in base_mi.get_editor_property("scalar_parameter_values"):
        mel.set_material_instance_scalar_parameter_value(mi, sp.parameter_info.name, sp.parameter_value)
    eal.save_loaded_asset(mi, False)
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, base.get_actor_location(), base.get_actor_rotation())
    a.set_actor_label("CS07_Restore_R%d" % k)
    a.set_folder_path("Story/CS07")
    c = a.static_mesh_component
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(base.static_mesh_component.static_mesh)
    c.set_material(0, mi)
    c.set_collision_profile_name("NoCollision")
    c.set_editor_property("cast_shadow", False)
    sc = base.get_actor_scale3d()
    a.set_actor_scale3d(unreal.Vector(sc.x * 2.0, sc.y, sc.z))
    a.set_actor_hidden_in_game(True)
    OVER.append(a)


def action(label, flag, show, hide):
    x = eas.spawn_actor_from_class(unreal.BBFlagAction, unreal.Vector(11334.0, 557.0, 1300.0), unreal.Rotator())
    x.set_actor_label(label)
    x.set_folder_path("Story/CS07")
    x.set_editor_property("trigger_flag", flag)
    x.set_editor_property("show_actors", show)
    x.set_editor_property("hide_actors", hide)
    x.set_editor_property("lock_player", False)
    return x


action("Act_EveMonTimeline", "eve_s1", [base], [A["CS07_Screen_Tracks"], A["CS07_Screen_Safety"]])
action("Act_RestoreMark1", "eve_s1_done", [OVER[0]], [])
action("Act_RestoreMark2", "eve_s2_done", [OVER[1]], [OVER[0]])
action("Act_RestoreMark3", "eve_s3_done", [OVER[2]], [OVER[1]])
les.save_current_level()
print("restore marks: 3 overlays + 4 actions")
# [AI] 끝
