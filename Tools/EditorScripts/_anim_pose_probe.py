# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: retargeted anims - bones whose local translation/scale differ from the reference pose, plus world head/hand/foot
opt = unreal.AnimPoseEvaluationOptions()
eal = unreal.EditorAssetLibrary

for path in ["/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo", "/Game/BeatBreaker/Characters/Anims/Retargeted/MF_Unarmed_Jog_Fwd_Mixamo"]:
    anim = unreal.load_asset(path)
    pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(anim, 0.0, opt)
    names = [str(n) for n in unreal.AnimPoseExtensions.get_bone_names(pose)]
    bad = []
    for n in names:
        t = unreal.AnimPoseExtensions.get_bone_pose(pose, n, unreal.AnimPoseSpaces.LOCAL)
        r = unreal.AnimPoseExtensions.get_ref_bone_pose(pose, n, unreal.AnimPoseSpaces.LOCAL)
        if n != "Hips" and ((t.translation - r.translation).length() > 0.05 * max(r.translation.length(), 0.01) or abs(t.scale3d.x - 1) > 0.01):
            bad.append((n, round(r.translation.length(), 2), round(t.translation.length(), 2), round(t.scale3d.x, 2)))
    print("==", path.split("/")[-1], "bad bones", len(bad), bad[:8])
    for b in ["Hips", "Head", "LeftHand", "RightHand", "LeftFoot", "RightFoot"]:
        w = unreal.AnimPoseExtensions.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation
        print("   %-9s %7.1f %7.1f %7.1f" % (b, w.x, w.y, w.z))
# [AI] 끝
