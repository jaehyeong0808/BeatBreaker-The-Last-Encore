import unreal
# Mixamo anim FBX (even after Blender cleanup) import into UE with Hips scale 100 and Hips translation x100.
# Divide the Hips track by its scale so it matches the clean skeleton (Hips scale 1). Safe to re-run.
eal = unreal.EditorAssetLibrary
opt = unreal.AnimPoseEvaluationOptions()
ANIMS = ["/Game/BeatBreaker/Characters/Anims/Standard_Run", "/Game/BeatBreaker/Characters/Anims/Mma_Kick",
         "/Game/BeatBreaker/Characters/Anims/Hip_Hop_Dancing"]
for p in ANIMS:
    a = unreal.load_asset(p)
    nkeys = unreal.AnimationLibrary.get_num_keys(a)
    length = a.get_play_length()
    pos, rot, scl = [], [], []
    s0 = None
    for i in range(nkeys):
        t = length * i / max(nkeys - 1, 1)
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(a, t, opt)
        tr = unreal.AnimPoseExtensions.get_bone_pose(pose, "Hips", unreal.AnimPoseSpaces.LOCAL)
        s = tr.scale3d.x
        s0 = s if s0 is None else s0
        pos.append(tr.translation * (1.0 / s))
        rot.append(tr.rotation)
        scl.append(unreal.Vector(1, 1, 1))
    if abs(s0 - 1.0) < 0.01:
        print(a.get_name(), "already scale 1, skip"); continue
    ok = a.get_editor_property("controller").set_bone_track_keys("Hips", pos, rot, scl, True)
    eal.save_asset(p)
    print(a.get_name(), "keys", nkeys, "hips scale was", round(s0, 2), "-> 1, z0", round(pos[0].z, 1), "ok", ok)
