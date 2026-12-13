# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: foot landing times of Hip_Hop_Dancing and the best beat phase for a 0.6 s beat (100 BPM in the source anim).
opt = unreal.AnimPoseEvaluationOptions()
APE = unreal.AnimPoseExtensions
dance = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Hip_Hop_Dancing")
L = dance.get_play_length()
FPS = 60.0
lz, rz = [], []
for i in range(int(L * FPS) + 1):
    pose = APE.get_anim_pose_at_time(dance, min(i / FPS, L), opt)
    lz.append(APE.get_bone_pose(pose, "LeftFoot", unreal.AnimPoseSpaces.WORLD).translation.z)
    rz.append(APE.get_bone_pose(pose, "RightFoot", unreal.AnimPoseSpaces.WORLD).translation.z)
lands = []
for z, name in ((lz, "L"), (rz, "R")):
    floor = min(z)
    up = False
    for i in range(1, len(z)):
        if z[i] > floor + 12:
            up = True
        elif up and z[i] < floor + 4:
            lands.append(round(i / FPS, 3))
            up = False
lands.sort()
print("landings", lands)
for period in (0.6, 0.3, 1.2):
    best = None
    for k in range(int(period * 100)):
        ph = k / 100.0
        err = sum(min((t - ph) % period, period - (t - ph) % period) for t in lands) / max(len(lands), 1)
        if best is None or err < best[1]:
            best = (ph, err)
    print("period", period, "best phase %.2f mean err %.3f" % best)
# [AI] 끝
