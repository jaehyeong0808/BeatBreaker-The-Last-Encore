# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# 2026-12-06: feet floated while walking/jogging. On Leon's skeleton the root bone IS "Hips", so
# "Force Root Lock" on the locomotion clips pinned the hips at the reference-pose height (98.9 cm) instead of the
# clip's own (walk ~94, jog ~88): the whole body hovered 5-10 cm while moving and lost its hip bob / sway.
# Fix: bake the forward travel out of the Hips track (subtract the straight-line drift over one loop, keep the
# per-frame sway, bob and rotation), then turn root motion and root lock off. The loop stays seamless because
# the drift is exactly start -> end. Backup: Saved\Backup_20261206_loco_rootlock. Re-running is harmless (drift ~0).
R = "/Game/BeatBreaker/Characters/Anims/Retargeted/"
NAMES = [m + "_" + d + "_Mixamo" for m in ("MF_Unarmed_Walk", "MF_Unarmed_Jog")
         for d in ("Fwd", "Fwd_Left", "Fwd_Right", "Left", "Right", "Bwd", "Bwd_Left", "Bwd_Right")]
opts = unreal.AnimPoseEvaluationOptions()
for n in NAMES:
    a = unreal.load_asset(R + n)
    a.set_editor_property("force_root_lock", False)
    a.set_editor_property("enable_root_motion", False)
    # raw-track getters return nothing on this data model: sample the Hips pose at every key instead
    nk = unreal.AnimationLibrary.get_num_keys(a)
    L = a.get_play_length()
    pos, rot, scl = [], [], []
    for i in range(nk):
        p = unreal.AnimPoseExtensions.get_anim_pose_at_time(a, L * i / (nk - 1), opts)
        tr = unreal.AnimPoseExtensions.get_bone_pose(p, "Hips", unreal.AnimPoseSpaces.LOCAL)
        pos.append(tr.translation)
        rot.append(tr.rotation)
        scl.append(tr.scale3d)
    d = pos[-1] - pos[0]
    new = []
    for i, v in enumerate(pos):
        f = i / (nk - 1)
        new.append(unreal.Vector(v.x - d.x * f, v.y - d.y * f, v.z))
    # Some jog clips (Fwd / Right / Bwd) do not move the hips at a steady speed (30-56 cm surge in one loop), so
    # remove the hips motion along the clip's travel axis completely and keep only the sideways sway + bob,
    # then centre the loop on the capsule (average = 0, like the idle pose).
    ux = (1.0 if "Left" in n else 0.0) - (1.0 if "Right" in n else 0.0)
    uy = (1.0 if "Fwd" in n else 0.0) - (1.0 if "Bwd" in n else 0.0)
    ul = (ux * ux + uy * uy) ** 0.5
    ux, uy = ux / ul, uy / ul
    new = [unreal.Vector(v.x - (v.x * ux + v.y * uy) * ux, v.y - (v.x * ux + v.y * uy) * uy, v.z) for v in new]
    mx = sum(v.x for v in new[:-1]) / (nk - 1)
    my = sum(v.y for v in new[:-1]) / (nk - 1)
    new = [unreal.Vector(v.x - mx, v.y - my, v.z) for v in new]
    ctrl = a.get_editor_property("controller")
    ctrl.set_bone_track_keys("Hips", new, rot, scl, True)
    unreal.EditorAssetLibrary.save_loaded_asset(a, False)
    zs = [v.z for v in pos]
    print("%-32s keys %d drift (%.1f, %.1f) -> 0, centre shift (%.1f, %.1f), hips x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (
        n, nk, d.x, d.y, mx, my, min(v.x for v in new), max(v.x for v in new), min(v.y for v in new), max(v.y for v in new), min(zs), max(zs)))
# [AI] 끝
