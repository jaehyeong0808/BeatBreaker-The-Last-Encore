# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, os, shutil
# 2026-12-06: "A 키가 이상해". The strafe-LEFT clips are not the mirror of the strafe-RIGHT ones: in Walk_Left /
# Jog_Left the hips, chest and feet are turned ~75 deg to the RIGHT (same side as in the Right clips), so moving left
# Leon faces right and backpedals - a crossover walk backwards. (Measured with _clip_facing.py: Left -76 / Right -75,
# while the diagonals are symmetric +-45.) Fix: rebuild MF_Unarmed_{Walk,Jog}_Left_Mixamo as the mirror image of
# MF_Unarmed_{Walk,Jog}_Right_Mixamo (same asset names, so the blend space and everything else stays as it is).
# Mirror: component space, plane x = sagittal plane of the reference pose (mesh +X = character left).
#   bone b, counterpart c (Left<->Right): rot_b' = S(rot_c * inv(ref_c))S * ref_b,  pos_b' = S pos_c
# Backup of the old Left clips: Saved\Backup_20261206_loco_leftmirror. Re-runnable (always rebuilt from Right).
R = "/Game/BeatBreaker/Characters/Anims/Retargeted/"
opt = unreal.AnimPoseEvaluationOptions()
W = unreal.AnimPoseSpaces.WORLD
LOC = unreal.AnimPoseSpaces.LOCAL
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
bk = os.path.join(proj, "Saved", "Backup_20261206_loco_leftmirror")


def swap(n):
    if n.startswith("Left"):
        return "Right" + n[4:]
    if n.startswith("Right"):
        return "Left" + n[5:]
    return n


def qmul(a, b):  # Hamilton product of (w, x, y, z)
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz,
            aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw)


def qt(q):
    return (q.w, q.x, q.y, q.z)


def qinv(a):
    return (a[0], -a[1], -a[2], -a[3])


def refl(a):  # conjugate a rotation by the reflection x -> -x
    return (a[0], a[1], -a[2], -a[3])


for g in ("Walk", "Jog"):
    src = unreal.load_asset(R + "MF_Unarmed_%s_Right_Mixamo" % g)
    dst = unreal.load_asset(R + "MF_Unarmed_%s_Left_Mixamo" % g)
    os.makedirs(bk, exist_ok=True)
    f = os.path.join(proj, "Content", "BeatBreaker", "Characters", "Anims", "Retargeted", dst.get_name() + ".uasset")
    if not os.path.exists(os.path.join(bk, dst.get_name() + ".uasset")):
        shutil.copy2(f, bk)
    skel = src.get_editor_property("skeleton")
    ref = unreal.AnimPoseExtensions.get_reference_pose(skel)
    bones = [str(b) for b in unreal.AnimPoseExtensions.get_bone_names(ref)]
    refw = {b: unreal.AnimPoseExtensions.get_bone_pose(ref, b, W) for b in bones}
    lx = refw["LeftUpLeg"].translation.x
    rx = refw["RightUpLeg"].translation.x
    plane = (lx + rx) * 0.5
    nk = unreal.AnimationLibrary.get_num_keys(src)
    L = src.get_play_length()
    keys = {b: ([], [], []) for b in bones}
    for i in range(nk):
        p = unreal.AnimPoseExtensions.get_anim_pose_at_time(src, L * i / (nk - 1), opt)
        world = {b: unreal.AnimPoseExtensions.get_bone_pose(p, b, W) for b in bones}
        out = p  # reuse the pose struct, overwrite every bone in hierarchy order (parents first)
        for b in bones:
            c = swap(b) if swap(b) in world else b
            tc = world[c]
            d = qmul(qt(tc.rotation), qinv(qt(refw[c].rotation)))
            q = qmul(refl(d), qt(refw[b].rotation))
            t = unreal.Transform()
            t.set_editor_property("translation", unreal.Vector(2 * plane - tc.translation.x, tc.translation.y, tc.translation.z))
            t.set_editor_property("rotation", unreal.Quat(q[1], q[2], q[3], q[0]))
            t.set_editor_property("scale3d", tc.scale3d)
            r = unreal.AnimPoseExtensions.set_bone_pose(out, t, b, W)  # structs are passed by value: use the returned pose
            if r is not None:
                out = r
        for b in bones:
            lt = unreal.AnimPoseExtensions.get_bone_pose(out, b, LOC)
            keys[b][0].append(lt.translation)
            keys[b][1].append(lt.rotation)
            keys[b][2].append(lt.scale3d)
    ctrl = dst.get_editor_property("controller")
    sctrl = src.get_editor_property("controller")
    try:
        ctrl.set_frame_rate(sctrl.get_model().get_frame_rate(), True)
    except Exception as e:
        print("frame rate:", e)
    ctrl.set_number_of_frames(unreal.FrameNumber(nk - 1), True)
    for b in bones:
        ctrl.set_bone_track_keys(b, keys[b][0], keys[b][1], keys[b][2], True)
    dst.set_editor_property("force_root_lock", False)
    dst.set_editor_property("enable_root_motion", False)
    unreal.EditorAssetLibrary.save_loaded_asset(dst, False)
    print("%s <- mirror of %s: %d keys, %.2f s (was %.2f s), plane x %.2f (LeftUpLeg %.1f, RightUpLeg %.1f)" % (
        dst.get_name(), src.get_name(), nk, dst.get_play_length(), L, plane, lx, rx))
# [AI] 끝
