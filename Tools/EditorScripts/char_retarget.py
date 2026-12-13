# IK rigs + retargeter (UE Mannequin -> Mixamo characters) and batch retarget of the mannequin locomotion ABP
import unreal
DEST = "/Game/BeatBreaker/Characters/Retarget"
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
manny = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
leon = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")

def get_or_create(name, cls, factory):
    p = DEST + "/" + name
    if eal.does_asset_exist(p):
        return unreal.load_asset(p)
    return at.create_asset(name, DEST, cls, factory)

def make_rig(name, mesh):
    rig = get_or_create(name, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(mesh)
    print(name, "auto retarget def:", c.apply_auto_generated_retarget_definition(), "auto fbik:", c.apply_auto_fbik())
    print("   root:", c.get_retarget_root(), "chains:", [str(ch.chain_name) for ch in c.get_retarget_chains()])
    eal.save_asset(rig.get_path_name())
    return rig

ik_manny = make_rig("IK_Manny", manny)
ik_mixamo = make_rig("IK_Mixamo", leon)

rtg = get_or_create("RTG_Manny_to_Mixamo", unreal.IKRetargeter, unreal.IKRetargetFactory())
rc = unreal.IKRetargeterController.get_controller(rtg)
S, T = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
rc.set_ik_rig(S, ik_manny); rc.set_ik_rig(T, ik_mixamo)
rc.set_preview_mesh(S, manny); rc.set_preview_mesh(T, leon)
rc.remove_all_ops()
rc.add_default_ops()
rc.assign_ik_rig_to_all_ops(S, ik_manny); rc.assign_ik_rig_to_all_ops(T, ik_mixamo)
rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
for i in range(rc.get_num_retarget_ops()):
    rc.run_op_initial_setup(i)
    print("op", i, rc.get_op_name(i))
# Mixamo is in T-pose, Manny in A-pose: align target pose to source
pose = rc.create_retarget_pose("Aligned", T)
rc.set_current_retarget_pose(pose, T)
rc.auto_align_all_bones(T, unreal.RetargetAutoAlignMethod.CHAIN_TO_CHAIN)
rc.snap_bone_to_ground("mixamorig:LeftToeBase", T)
for ch in ["LeftArm", "RightArm", "LeftLeg", "RightLeg", "Spine", "Head"]:
    print("  map", ch, "<-", rc.get_source_chain(ch))
eal.save_asset(rtg.get_path_name())

ar = unreal.AssetRegistryHelpers.get_asset_registry()
srcs = [ar.get_asset_by_object_path(p) for p in ["/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed"]]
out = unreal.IKRetargetBatchOperation.duplicate_and_retarget(srcs, manny, leon, rtg, "", "", "", "_Mixamo", True, True)
print("retargeted", len(out))
for a in out:
    print("  ", a.package_name, a.asset_class_path.asset_name)
    eal.save_asset(str(a.package_name))
