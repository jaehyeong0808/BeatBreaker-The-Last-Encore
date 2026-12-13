# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# Facing of hips / chest / head / feet in each locomotion clip, as yaw relative to the same bone in Walk_Fwd
# (0 = faces forward like the forward walk, + = turned toward the character's left, - = right). Averaged over the clip.
R = "/Game/BeatBreaker/Characters/Anims/Retargeted/"
opt = unreal.AnimPoseEvaluationOptions()
CS = unreal.AnimPoseSpaces.WORLD
BONES = ("Hips", "Spine2", "Head", "LeftFoot", "RightFoot")
NAMES = ["MF_Unarmed_%s_%s_Mixamo" % (g, d) for g in ("Walk", "Jog") for d in ("Fwd", "Left", "Right", "Bwd", "Fwd_Left", "Fwd_Right", "Bwd_Left", "Bwd_Right")]


def yaws(a, n=24):
    L = a.get_play_length()
    acc = {b: [0.0, 0.0] for b in BONES}
    for i in range(n):
        p = unreal.AnimPoseExtensions.get_anim_pose_at_time(a, L * i / n, opt)
        for b in BONES:
            q = unreal.AnimPoseExtensions.get_bone_pose(p, b, CS).rotation
            ax = q.get_axis_x()
            acc[b][0] += ax.x
            acc[b][1] += ax.y
    return {b: math.degrees(math.atan2(acc[b][1], acc[b][0])) for b in BONES}


ref = yaws(unreal.load_asset(R + NAMES[0]))
print("%-34s %s" % ("clip", "  ".join("%9s" % b for b in BONES)))
for n in NAMES:
    y = yaws(unreal.load_asset(R + n))
    # mesh +X = character left, so a positive angle change of the axis toward +X... report signed difference
    print("%-34s %s" % (n, "  ".join("%9.0f" % (((ref[b] - y[b]) + 180) % 360 - 180) for b in BONES)))
# [AI] 끝
