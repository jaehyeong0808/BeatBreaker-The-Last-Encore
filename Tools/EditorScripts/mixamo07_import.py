import unreal, os
# (2026-12-13) cutscene 07 (stage reunion) clips, copy of mixamo04_import. Step 1/3 for the cutscene 03 Mixamo anims (Saved/Mixamo_03, FBX Binary, Without Skin, 30 fps):
# raw import onto leon_Skeleton (same 65 bone names; UE strips "mixamorig:"). The raw clips are WRONG on Leon
# (X Bot bones point +Y, leon's -Y, hips 90 deg off) -> run mixamo03_retarget next, then mixamo03_mirror.
# Z_TPose.fbx (Mixamo "T-Pose") is the reference pose for the retarget.
SRC = r"C:\UE\BeatBreaker_1210_test\Asset_Test\Saved\Mixamo_03"
DST = "/Game/BeatBreaker/Characters/Anims/Story/CS07"
skel = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon_Skeleton")
assert skel
at = unreal.AssetToolsHelpers.get_asset_tools()
tasks = []
ONLY = [n + ".fbx" for n in ["A_WalkSlow", "K_ButtonPush", "K_SitHighClap", "E_NervousLook", "E_Rejected", "E_Agreeing", "E_Relieved", "E_Shrug", "E_Thinking"]]
for fn in ONLY:
    if not fn.lower().endswith(".fbx"):
        continue
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, fn)
    t.destination_path = DST
    t.destination_name = "MX_" + fn[:-4]
    t.automated = True; t.replace_existing = True; t.save = True
    ui = unreal.FbxImportUI()
    ui.import_mesh = False; ui.import_as_skeletal = True; ui.import_animations = True
    ui.import_materials = False; ui.import_textures = False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_ANIMATION
    ui.skeleton = skel
    ad = ui.anim_sequence_import_data
    ad.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    ad.set_editor_property("import_bone_tracks", True)
    t.options = ui
    tasks.append(t)
at.import_asset_tasks(tasks)
for t in tasks:
    paths = [p for p in t.imported_object_paths if isinstance(unreal.load_asset(p), unreal.AnimSequence)]
    print(os.path.basename(t.filename), "->", paths[0] if paths else "FAILED")
