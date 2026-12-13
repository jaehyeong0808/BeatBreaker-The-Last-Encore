# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: tempo of Hip_Hop_Dancing from head height and foot heights (autocorrelation peaks), 30 fps samples.
opt = unreal.AnimPoseEvaluationOptions()
APE = unreal.AnimPoseExtensions
dance = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Hip_Hop_Dancing")
L = dance.get_play_length()
FPS = 30.0
bones = ["Head", "Spine2", "LeftFoot", "RightFoot", "LeftHand", "RightHand"]
data = {b: [] for b in bones}
for i in range(int(L * FPS) + 1):
    pose = APE.get_anim_pose_at_time(dance, min(i / FPS, L), opt)
    for b in bones:
        data[b].append(APE.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation)

def ac_peaks(sig, name):
    m = sum(sig) / len(sig)
    z = [v - m for v in sig]
    r = []
    for lag in range(6, 75):
        num = sum(z[i] * z[i + lag] for i in range(len(z) - lag))
        den = (sum(v * v for v in z[:len(z) - lag]) * sum(v * v for v in z[lag:])) ** 0.5
        r.append(num / den if den else 0)
    peaks = [(round((k + 6) / FPS, 3), round(r[k], 2)) for k in range(1, len(r) - 1) if r[k] > r[k - 1] and r[k] >= r[k + 1] and r[k] > 0.1]
    print("%-14s range %6.1f  ac peaks %s" % (name, max(sig) - min(sig), peaks[:6]))

ac_peaks([v.z for v in data["Head"]], "head z")
ac_peaks([v.z for v in data["Spine2"]], "spine2 z")
ac_peaks([v.z for v in data["LeftFoot"]], "lfoot z")
ac_peaks([v.z for v in data["RightFoot"]], "rfoot z")
ac_peaks([v.z for v in data["LeftHand"]], "lhand z")
ac_peaks([v.z for v in data["RightHand"]], "rhand z")
hz = [v.z for v in data["Head"]]
mins = [round(i / FPS, 2) for i in range(2, len(hz) - 2) if hz[i] < hz[i - 1] and hz[i] <= hz[i + 1] and hz[i] < hz[i - 2] and hz[i] <= hz[i + 2]]
print("head z minima", mins)
# [AI] 끝
