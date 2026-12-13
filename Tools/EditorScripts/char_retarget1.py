# Step 1: retargeter asset (Manny -> Mixamo), default ops, chain mapping. Saved, no pose edits.
import unreal
DEST = "/Game/BeatBreaker/Characters/Retarget"
at = unreal.AssetToolsHelpers.get_asset_tools(); eal = unreal.EditorAssetLibrary
manny = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
leon = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")
ik_manny = unreal.load_asset(DEST + "/IK_Manny"); ik_mixamo = unreal.load_asset(DEST + "/IK_Mixamo")
p = DEST + "/RTG_Manny_to_Mixamo"
rtg = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset("RTG_Manny_to_Mixamo", DEST, unreal.IKRetargeter, unreal.IKRetargetFactory())
rc = unreal.IKRetargeterController.get_controller(rtg)
S, T = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
rc.set_ik_rig(S, ik_manny); rc.set_ik_rig(T, ik_mixamo)
rc.set_preview_mesh(S, manny); rc.set_preview_mesh(T, leon)
if rc.get_num_retarget_ops() == 0:
    rc.add_default_ops()
rc.assign_ik_rig_to_all_ops(S, ik_manny); rc.assign_ik_rig_to_all_ops(T, ik_mixamo)
rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
print("ops:", [str(rc.get_op_name(i)) for i in range(rc.get_num_retarget_ops())])
for ch in ["Spine", "Head", "LeftArm", "RightArm", "LeftLeg", "RightLeg", "LeftClavicle"]:
    print("  map", ch, "<-", rc.get_source_chain(ch))
print("saved", eal.save_asset(p))
