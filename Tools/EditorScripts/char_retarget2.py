# Step 2: with the retargeter editor open, make an aligned target pose (Mixamo T-pose -> match Manny A-pose)
import unreal
p = "/Game/BeatBreaker/Characters/Retarget/RTG_Manny_to_Mixamo"
rtg = unreal.load_asset(p)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([rtg])
rc = unreal.IKRetargeterController.get_controller(rtg)
T = unreal.RetargetSourceOrTarget.TARGET
print("poses:", list(rc.get_retarget_poses(T).keys()), "current:", rc.get_current_retarget_pose_name(T))
name = "Aligned"
if name not in [str(k) for k in rc.get_retarget_poses(T).keys()]:
    name = rc.create_retarget_pose(name, T)
    print("created", name)
rc.set_current_retarget_pose(name, T)
rc.auto_align_all_bones(T, unreal.RetargetAutoAlignMethod.CHAIN_TO_CHAIN)
print("aligned; current:", rc.get_current_retarget_pose_name(T))
print("saved", unreal.EditorAssetLibrary.save_asset(p))
