# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: find the hit frame of Mma_Kick (foot farthest from the hips) and the bounce tempo of Hip_Hop_Dancing (Hips height period).
opt = unreal.AnimPoseEvaluationOptions()
APE = unreal.AnimPoseExtensions
A = "/Game/BeatBreaker/Characters/Anims/"

def samples(anim, bones, fps=60.0):
    L = anim.get_play_length()
    out = []
    n = int(L * fps)
    for i in range(n + 1):
        t = min(i / fps, L)
        pose = APE.get_anim_pose_at_time(anim, t, opt)
        out.append((t, {b: APE.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation for b in bones}))
    return L, out

kick = unreal.load_asset(A + "Mma_Kick")
L, s = samples(kick, ["Hips", "LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase"])
print("Mma_Kick length %.3f" % L)
best = {}
for t, p in s:
    h = p["Hips"]
    for f in ["LeftFoot", "RightFoot"]:
        v = p[f] - h
        d = (v.x * v.x + v.y * v.y) ** 0.5
        z = p[f].z
        if f not in best or z > best[f][2]:
            best[f] = (t, d, z)
    if abs(t * 10 - round(t * 10)) < 1e-3:
        print("  t %.2f  hips(%.0f,%.0f,%.0f)  L(%.0f,%.0f,%.0f)  R(%.0f,%.0f,%.0f)" % (t, h.x, h.y, h.z, p["LeftFoot"].x, p["LeftFoot"].y, p["LeftFoot"].z, p["RightFoot"].x, p["RightFoot"].y, p["RightFoot"].z))
print("highest foot", best)

dance = unreal.load_asset(A + "Hip_Hop_Dancing")
L, s = samples(dance, ["Hips", "LeftFoot", "RightFoot"], 30.0)
print("Hip_Hop_Dancing length %.3f frames %d" % (L, len(s)))
z = [p["Hips"].z for t, p in s]
m = sum(z) / len(z)
z = [v - m for v in z]
# autocorrelation over lags 0.25 .. 1.6 s
res = []
for lag in range(8, 49):
    num = sum(z[i] * z[i + lag] for i in range(len(z) - lag))
    den = (sum(v * v for v in z[:len(z) - lag]) * sum(v * v for v in z[lag:])) ** 0.5
    res.append((lag / 30.0, num / den if den else 0))
res.sort(key=lambda r: -r[1])
print("hips z autocorr best lags", [(round(a, 3), round(b, 2)) for a, b in res[:8]])
# local minima of hips z (down beats)
mins = [s[i][0] for i in range(2, len(z) - 2) if z[i] < z[i - 1] and z[i] <= z[i + 1] and z[i] < z[i - 2] and z[i] <= z[i + 2] and z[i] < -0.5]
print("hips z minima times", [round(t, 2) for t in mins])
print("hips z range %.1f" % (max(z) - min(z)))
print("hips xy start", s[0][1]["Hips"], "end", s[-1][1]["Hips"])
# [AI] 끝
