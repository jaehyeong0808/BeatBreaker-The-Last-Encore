# Fight anims (2026-12-04): IK rig for the UE4 mannequin (RamsterZ pack) + RTG_UE4_to_Mixamo, opened in the editor
# with an "Aligned" target pose (the pose functions crash without the editor window, see 18장).
import unreal
DEST = "/Game/BeatBreaker/Characters/Retarget"
at = unreal.AssetToolsHelpers.get_asset_tools(); eal = unreal.EditorAssetLibrary
ue4 = unreal.load_asset("/Game/RamsterZ_FreeAnims_Volume1/Demo/Mannequin/Character/Mesh/SK_Mannequin")
leon = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")
p = DEST + "/IK_UE4"
rig = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset("IK_UE4", DEST, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
c = unreal.IKRigController.get_controller(rig)
c.set_skeletal_mesh(ue4)
print("IK_UE4 auto def:", c.apply_auto_generated_retarget_definition(), "fbik:", c.apply_auto_fbik())
print("   root:", c.get_retarget_root(), "chains:", [str(ch.chain_name) for ch in c.get_retarget_chains()])
eal.save_asset(p)
ik_mixamo = unreal.load_asset(DEST + "/IK_Mixamo")
rp = DEST + "/RTG_UE4_to_Mixamo"
rtg = unreal.load_asset(rp) if eal.does_asset_exist(rp) else at.create_asset("RTG_UE4_to_Mixamo", DEST, unreal.IKRetargeter, unreal.IKRetargetFactory())
rc = unreal.IKRetargeterController.get_controller(rtg)
S, T = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
rc.set_ik_rig(S, rig); rc.set_ik_rig(T, ik_mixamo)
rc.set_preview_mesh(S, ue4); rc.set_preview_mesh(T, leon)
if rc.get_num_retarget_ops() == 0:
    rc.add_default_ops()
rc.assign_ik_rig_to_all_ops(S, rig); rc.assign_ik_rig_to_all_ops(T, ik_mixamo)
rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
for ch in ["Spine", "Head", "LeftArm", "RightArm", "LeftLeg", "RightLeg", "LeftClavicle"]:
    print("  map", ch, "<-", rc.get_source_chain(ch))
eal.save_asset(rp)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([rtg])
print("editor opened")
