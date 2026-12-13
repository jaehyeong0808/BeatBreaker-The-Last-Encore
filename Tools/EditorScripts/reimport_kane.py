# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# 2026-12-11: reimport Kane's mesh: right-arm weights mirrored from the left (bl_mirror_arm_weights.py) and all bone rolls aligned to Leon's (bl_fix_bone_roll.py).
P = "/Game/BeatBreaker/Characters/Kane/kane"
m = unreal.load_asset(P)
mats = [(s.material_slot_name, s.material_interface) for s in m.materials]
phys = m.physics_asset
skel = m.skeleton
pp = m.get_editor_property("post_process_anim_blueprint")
print("before", [(str(n), mi.get_name() if mi else None) for n, mi in mats], phys, skel.get_name(), pp)
ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", True)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
ui.set_editor_property("skeleton", skel)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.set_editor_property("import_animations", False)
ui.set_editor_property("create_physics_asset", False)
ui.skeletal_mesh_import_data.set_editor_property("import_morph_targets", True)
task = unreal.AssetImportTask()
task.set_editor_property("filename", r"C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\Characters\UE\kane_rollfix.fbx")
task.set_editor_property("destination_path", "/Game/BeatBreaker/Characters/Kane")
task.set_editor_property("destination_name", "kane")
task.set_editor_property("replace_existing", True)
task.set_editor_property("automated", True)
task.set_editor_property("save", False)
task.set_editor_property("options", ui)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
print("imported", task.get_editor_property("imported_object_paths"))
m = unreal.load_asset(P)
after = [(s.material_slot_name, s.material_interface) for s in m.materials]
print("after", [(str(n), mi.get_name() if mi else None) for n, mi in after], m.physics_asset, m.skeleton.get_name())
if len(after) == len(mats):
    sl = m.materials
    for i, (n, mi) in enumerate(mats):
        s = sl[i]; s.material_interface = mi; s.material_slot_name = n; sl[i] = s
    m.set_editor_property("materials", sl)
if m.physics_asset != phys:
    m.set_editor_property("physics_asset", phys)
unreal.EditorAssetLibrary.save_asset(P)
print("final", [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in m.materials], m.physics_asset)
# [AI] 끝
