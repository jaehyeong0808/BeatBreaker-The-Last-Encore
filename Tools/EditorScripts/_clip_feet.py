# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# Which way do the feet slide in each locomotion clip (component space)? The planted (lowest) foot must move opposite
# to the travel direction. Also lists the blend space samples. Mesh space: +Y = character forward for UE mannequin
# retargets is not guaranteed, so Fwd clip is the reference.
BS = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Retargeted/BS_Idle_Walk_Run_Mixamo.BS_Idle_Walk_Run_Mixamo")
print("BS", BS)
clips = []
for s in BS.get_editor_property("sample_data"):
    a = s.get_editor_property("animation")
    v = s.get_editor_property("sample_value")
    print("sample (%.0f, %.0f) %s rate %.2f" % (v.x, v.y, a.get_name() if a else None, s.get_editor_property("rate_scale")))
    if a and a not in clips:
        clips.append(a)
opt = unreal.AnimPoseEvaluationOptions()
CS = unreal.AnimPoseSpaces.WORLD
for a in clips:
    L = unreal.AnimationLibrary.get_sequence_length(a) if hasattr(unreal.AnimationLibrary, "get_sequence_length") else a.get_editor_property("sequence_length")
    n = 60
    prev = None
    sx = sy = 0.0
    cnt = 0
    for i in range(n + 1):
        t = L * i / n
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(a, t, opt)
        lf = unreal.AnimPoseExtensions.get_bone_pose(pose, "LeftFoot", CS).translation
        rf = unreal.AnimPoseExtensions.get_bone_pose(pose, "RightFoot", CS).translation
        low, name = (lf, "L") if lf.z < rf.z else (rf, "R")
        if prev and prev[1] == name:
            sx += low.x - prev[0].x
            sy += low.y - prev[0].y
            cnt += 1
        prev = (low, name)
    hips = unreal.AnimPoseExtensions.get_bone_pose(unreal.AnimPoseExtensions.get_anim_pose_at_time(a, 0.0, opt), "Hips", CS)
    fx = hips.rotation.get_axis_x()
    print("%-36s len %.2f  planted-foot slide per s (x %.0f, y %.0f)  hips fwd (%.2f, %.2f, %.2f)" % (
        a.get_name(), L, sx / L, sy / L, fx.x, fx.y, fx.z))
# [AI] 끝
