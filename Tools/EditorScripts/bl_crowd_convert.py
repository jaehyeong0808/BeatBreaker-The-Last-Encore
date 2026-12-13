# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import bpy, sys, os
# (2026-12-12) Crowd characters: clean the poly.pizza glb for Unreal. Every file carries a stray unparented 2 m
# "Icosphere" mesh, which the UE import merged into the skeletal mesh (giant shapes over the whole stage).
# Deletes it, keeps only the Run / Idle clips, writes a new glb.
# blender.exe -b --factory-startup --python bl_crowd_convert.py -- <in.glb> <out.glb> [inspect]
argv = sys.argv[sys.argv.index("--") + 1:]
src, dst = argv[0], argv[1]
inspect = len(argv) > 2 and argv[2] == "inspect"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in bpy.data.objects:
    print("OBJ", o.name, o.type, "parent", o.parent.name if o.parent else None, "scale", tuple(round(s, 3) for s in o.scale),
          "dims", tuple(round(d, 3) for d in o.dimensions), "mods", [m.type for m in o.modifiers])
print("ACTIONS", [a.name for a in bpy.data.actions])
if inspect:
    sys.exit(0)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
# keep only the clips the flashback uses (smaller files)
keep = [a for a in bpy.data.actions if a.name.split("|")[-1] in ("Run", "Idle", "Female_Run", "Female_Idle")]
for a in list(bpy.data.actions):
    if a not in keep:
        bpy.data.actions.remove(a)
if arm.animation_data is None:
    arm.animation_data_create()
arm.animation_data.action = None
for tr in list(arm.animation_data.nla_tracks):
    arm.animation_data.nla_tracks.remove(tr)
for a in keep:
    a.use_fake_user = True
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.parent is None:
        print("DELETE stray", o.name)
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS",
                          export_force_sampling=True, export_skins=True, export_def_bones=False)
print("EXPORTED", dst, os.path.getsize(dst))
# [AI] 끝
