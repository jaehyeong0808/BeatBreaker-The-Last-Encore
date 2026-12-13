# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
D = "/Game/BeatBreaker/Cutscene/Opening/TeamRig"
eal = unreal.EditorAssetLibrary
rtg = unreal.load_asset(D + "/RTG_RionTeam_to_Leon")
rc = unreal.IKRetargeterController.get_controller(rtg)
for i in reversed(range(rc.get_num_retarget_ops())):
    if str(rc.get_op_name(i)).endswith("_0"):
        rc.remove_retarget_op(i)
print("ops", [str(rc.get_op_name(i)) for i in range(rc.get_num_retarget_ops())])
eal.save_asset(D + "/RTG_RionTeam_to_Leon")
for p in ["/Game/SK_RionTeam_Anim_Leon", "/Game/BeatBreaker/Cutscene/Opening/A_Rion_PhoneRef_Leon"]:
    if eal.does_asset_exist(p): eal.delete_asset(p)
src_mesh = unreal.load_asset(D + "/SK_RionTeam"); tgt_mesh = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")
res = unreal.IKRetargetBatchOperation.duplicate_and_retarget([eal.find_asset_data(D + "/SK_RionTeam_Anim")], src_mesh, tgt_mesh, rtg, "", "", "", "_Leon", False, True)
p = str(res[0].package_name)
eal.rename_asset(p, "/Game/BeatBreaker/Cutscene/Opening/A_Rion_PhoneRef_Leon")
eal.save_asset("/Game/BeatBreaker/Cutscene/Opening/A_Rion_PhoneRef_Leon")
print("ok", p)
# [AI] 끝
