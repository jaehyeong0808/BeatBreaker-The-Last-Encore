# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Contact moments of the retargeted fight anims: local maxima of hand / foot reach (horizontal distance from the hips),
# plus root travel. Used for the beat-quantised impacts in BBBeatFight.
opt = unreal.AnimPoseEvaluationOptions()
APE = unreal.AnimPoseExtensions
D = "/Game/BeatBreaker/Characters/Anims/Fight/"
NAMES = ["MM_Attack_01_Mixamo", "MM_Attack_02_Mixamo", "MM_Attack_03_Mixamo", "MM_ChargedAttack_Mixamo", "MM_Dash_Mixamo",
         "H2H_PunchCombo01_Mixamo", "H2H_PunchCombo02_Mixamo", "H2H_PunchCombo03_Mixamo",
         "H2H_Kick01_Mixamo", "H2H_Kick02_Mixamo", "H2H_Kick03_Mixamo", "H2H_Kick04_Mixamo", "Paired_PushShove_Att_Mixamo"]
EXT = ["LeftHand", "RightHand", "LeftFoot", "RightFoot"]
for n in NAMES:
    a = unreal.load_asset(D + n)
    L = a.get_play_length()
    fps = 60.0
    rows = []
    for i in range(int(L * fps) + 1):
        t = min(i / fps, L)
        pose = APE.get_anim_pose_at_time(a, t, opt)
        h = APE.get_bone_pose(pose, "Hips", unreal.AnimPoseSpaces.WORLD).translation
        r = {}
        for b in EXT:
            p = APE.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation - h
            r[b] = (p.x * p.x + p.y * p.y) ** 0.5
        rows.append((t, h, r))
    peaks = []
    for b in EXT:
        v = [row[2][b] for row in rows]
        for i in range(3, len(v) - 3):
            if v[i] >= max(v[i - 3:i + 4]) and v[i] > (60 if "Hand" in b else 70):
                peaks.append((round(rows[i][0], 3), b, round(v[i])))
    peaks.sort()
    h0, h1 = rows[0][1], rows[-1][1]
    print("%-28s len %.3f  root travel (%.0f,%.0f)  reach peaks %s" % (n, L, h1.x - h0.x, h1.y - h0.y, peaks[:8]))
# [AI] 끝
