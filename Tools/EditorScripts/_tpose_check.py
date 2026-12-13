# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Is an anim stuck in the ref (T) pose? Compare LeftArm / LeftForeArm local rotation over time with the ref pose.
eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
names = {}
for p in eal.list_assets("/Game/BeatBreaker/Characters/Anims", recursive=True, include_folder=False):
    names[p.split(".")[-1]] = p
mesh = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon") if eal.does_asset_exist("/Game/BeatBreaker/Characters/Leon/leon") else None
ref_anim = unreal.load_asset(names["MM_Idle_Mixamo"])


def rot(anim, bone, t):
    tr = AL.get_bone_pose_for_time(anim, bone, t, False)
    return tr.rotation


def ang(q1, q2):
    d = abs(q1.x * q2.x + q1.y * q2.y + q1.z * q2.z + q1.w * q2.w)
    import math
    return math.degrees(2 * math.acos(min(1.0, d)))


for n in sorted(names):
    a = unreal.load_asset(names[n])
    if not isinstance(a, unreal.AnimSequence):
        continue
    L = a.get_play_length()
    vals = []
    for bone in ("LeftArm", "LeftForeArm", "RightArm"):
        qs = [rot(a, bone, L * f) for f in (0.0, 0.3, 0.6, 0.9)]
        span = max(ang(qs[0], q) for q in qs)
        vs_idle = ang(qs[1], rot(ref_anim, bone, 0.5))
        vals.append("%s span %.0f vsIdle %.0f" % (bone, span, vs_idle))
    print("TP %-34s %5.2fs  %s" % (n, L, " | ".join(vals)))
# [AI] 끝
