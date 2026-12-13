# Fight anims step 2 (editor of RTG_UE4_to_Mixamo already open): Aligned target pose, then batch-retarget
# the fight / gesture anims from Manny and the UE4 mannequin into /Game/BeatBreaker/Characters/Anims/Fight.
import unreal
eal = unreal.EditorAssetLibrary
DEST = "/Game/BeatBreaker/Characters/Anims/Fight"
R = "/Game/BeatBreaker/Characters/Retarget"
rp = R + "/RTG_UE4_to_Mixamo"
rtg_ue4 = unreal.load_asset(rp)
rc = unreal.IKRetargeterController.get_controller(rtg_ue4)
T = unreal.RetargetSourceOrTarget.TARGET
name = "Aligned"
if name not in [str(k) for k in rc.get_retarget_poses(T).keys()]:
    name = rc.create_retarget_pose(name, T)
rc.set_current_retarget_pose(name, T)
rc.auto_align_all_bones(T, unreal.RetargetAutoAlignMethod.CHAIN_TO_CHAIN)
eal.save_asset(rp)
print("aligned", rc.get_current_retarget_pose_name(T))
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(rtg_ue4)

ar = unreal.AssetRegistryHelpers.get_asset_registry()
leon = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")
MAN = "/Game/Characters/Mannequins/Anims/"
RZ = "/Game/RamsterZ_FreeAnims_Volume1/AnimationSequence/"
jobs = [
    (R + "/RTG_Manny_to_Mixamo", "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple",
     [MAN + "Unarmed/Attack/MM_Attack_01", MAN + "Unarmed/Attack/MM_Attack_02", MAN + "Unarmed/Attack/MM_Attack_03",
      MAN + "Unarmed/Attack/MM_ChargedAttack", MAN + "Unarmed/Jump/MM_Dash",
      MAN + "Rifle/HitReact/MM_HitReact_Front_Lgt_01", MAN + "Rifle/HitReact/MM_HitReact_Front_Lgt_02",
      MAN + "Rifle/HitReact/MM_HitReact_Front_Med_01", MAN + "Rifle/HitReact/MM_HitReact_Front_Hvy_01",
      MAN + "Rifle/HitReact/MM_HitReact_Back_Med_01"]),
    (rp, "/Game/RamsterZ_FreeAnims_Volume1/Demo/Mannequin/Character/Mesh/SK_Mannequin",
     [RZ + "H2H/H2H_PunchCombo01", RZ + "H2H/H2H_PunchCombo02", RZ + "H2H/H2H_PunchCombo03",
      RZ + "H2H/H2H_Kick01", RZ + "H2H/H2H_Kick02", RZ + "H2H/H2H_Kick03", RZ + "H2H/H2H_Kick04",
      RZ + "H2H/H2H_Idle", RZ + "H2H/Standing_Idle", RZ + "Paired/Paired_PushShove_Att", RZ + "Paired/Paired_PushShove_Vic",
      RZ + "TalkGesture/TalkGesture_Dramatic01", RZ + "TalkGesture/TalkGesture_Dramatic02",
      RZ + "SillyGesture/SillyGesture01"]),
]
for rtg_path, src_mesh, anims in jobs:
    rtg = unreal.load_asset(rtg_path)
    srcm = unreal.load_asset(src_mesh)
    srcs = []
    for a in anims:
        n = a.split("/")[-1]
        if eal.does_asset_exist(DEST + "/" + n + "_Mixamo"):
            continue
        d = ar.get_asset_by_object_path(a + "." + n)
        if d.is_valid():
            srcs.append(d)
        else:
            print("missing", a)
    if not srcs:
        continue
    out = unreal.IKRetargetBatchOperation.duplicate_and_retarget(srcs, srcm, leon, rtg, "", "", "", "_Mixamo", False, True)
    print(rtg_path.split("/")[-1], "->", len(out))
for p in [p.split(".")[0] for p in eal.list_assets("/Game", recursive=False, include_folder=False)]:
    n = p.split("/")[-1]
    if n.endswith("_Mixamo"):
        eal.save_asset(p)
        print("  move", n, eal.rename_asset(p, DEST + "/" + n))
eal.save_directory(DEST)
for p in eal.list_assets(DEST, recursive=False, include_folder=False):
    a = unreal.load_asset(p)
    print("  %-40s %.3f" % (p.split("/")[-1].split(".")[0], a.get_play_length()))
