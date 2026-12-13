# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Natural ground speed of the locomotion clips: root (or hips) travel over one loop / length,
# plus planted-foot speed relative to the root (stride speed) when the root is locked.
R = "/Game/BeatBreaker/Characters/Anims/Retargeted/"
opts = unreal.AnimPoseEvaluationOptions()
for n in ("MF_Unarmed_Walk_Fwd_Mixamo", "MF_Unarmed_Jog_Fwd_Mixamo", "MF_Unarmed_Walk_Right_Mixamo", "MF_Unarmed_Jog_Right_Mixamo", "MM_Idle_Mixamo"):
    a = unreal.load_asset(R + n)
    L = a.get_play_length()
    p0 = unreal.AnimPoseExtensions.get_anim_pose_at_time(a, 0.0, opts)
    bones = [str(b) for b in unreal.AnimPoseExtensions.get_bone_names(p0)]
    root = bones[0]
    def at(t, b, sp=unreal.AnimPoseSpaces.WORLD):
        p = unreal.AnimPoseExtensions.get_anim_pose_at_time(a, t, opts)
        return unreal.AnimPoseExtensions.get_bone_pose(p, b, sp).translation
    r0, r1 = at(0.0, root), at(L - 0.001, root)
    h0, h1 = at(0.0, "Hips"), at(L - 0.001, "Hips")
    # stride: lowest toe over the clip, its horizontal speed while near the lowest point (component space)
    N = 60
    samples = []
    for i in range(N + 1):
        t = L * i / N
        samples.append((t, at(t, "LeftToeBase"), at(t, "RightToeBase")))
    lo = min(min(s[1].z, s[2].z) for s in samples)
    sp = []
    for i in range(1, len(samples)):
        dt = samples[i][0] - samples[i - 1][0]
        for k in (1, 2):
            if samples[i][k].z < lo + 2.0:
                d = samples[i][k] - samples[i - 1][k]
                sp.append(((d.x ** 2 + d.y ** 2) ** 0.5 / dt, d.x / dt, d.y / dt))
    avg = sum(s[0] for s in sp) / max(len(sp), 1)
    print("%-30s len %.3f root %s d=(%.1f,%.1f,%.1f) hips d=(%.1f,%.1f) | planted toe speed %.0f cm/s (n=%d, dx %.0f dy %.0f) toe low z %.1f hips z %.1f" % (
        n, L, root, r1.x - r0.x, r1.y - r0.y, r1.z - r0.z, h1.x - h0.x, h1.y - h0.y, avg, len(sp),
        sum(s[1] for s in sp) / max(len(sp), 1), sum(s[2] for s in sp) / max(len(sp), 1), lo, h0.z))
# [AI] 끝
