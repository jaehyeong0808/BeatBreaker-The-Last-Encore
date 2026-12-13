# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
D = "/Game/BeatBreaker/Cutscene/Opening/TeamRig"
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
src_mesh = unreal.load_asset(D + "/SK_RionTeam")
tgt_mesh = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")
if not eal.does_asset_exist(D + "/IK_RionTeam"):
    eal.duplicate_asset("/Game/BeatBreaker/Characters/Retarget/IK_Mixamo", D + "/IK_RionTeam")
ik_src = unreal.load_asset(D + "/IK_RionTeam")
ic = unreal.IKRigController.get_controller(ik_src)
print("compatible", ic.is_skeletal_mesh_compatible(src_mesh))
ic.set_skeletal_mesh(src_mesh)
print("src root", ic.get_retarget_root(), "chains", len(ic.get_retarget_chains()))
ik_tgt = unreal.load_asset("/Game/BeatBreaker/Characters/Retarget/IK_Mixamo")
name = "RTG_RionTeam_to_Leon"
if eal.does_asset_exist(D + "/" + name):
    eal.delete_asset(D + "/" + name)
rtg = at.create_asset(name, D, unreal.IKRetargeter, unreal.IKRetargetFactory())
rc = unreal.IKRetargeterController.get_controller(rtg)
rc.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, ik_src)
rc.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, ik_tgt)
rc.add_default_ops()
rc.assign_ik_rig_to_all_ops(unreal.RetargetSourceOrTarget.SOURCE, ik_src)
rc.assign_ik_rig_to_all_ops(unreal.RetargetSourceOrTarget.TARGET, ik_tgt)
rc.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, src_mesh)
rc.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, tgt_mesh)
rc.auto_map_chains(unreal.AutoMapChainType.EXACT, True)
print("ops", [rc.get_op_name(i) for i in range(rc.get_num_retarget_ops())])
eal.save_asset(D + "/IK_RionTeam"); eal.save_asset(D + "/" + name)
anim = unreal.EditorAssetLibrary.find_asset_data(D + "/SK_RionTeam_Anim")
res = unreal.IKRetargetBatchOperation.duplicate_and_retarget([anim], src_mesh, tgt_mesh, rtg, "", "", "", "_Leon", False, True)
print("retargeted", [str(r.package_name) for r in res])
# [AI] 끝
