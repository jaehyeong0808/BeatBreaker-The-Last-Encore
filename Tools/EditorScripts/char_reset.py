import unreal
# Delete the first character import (bad Hips bone scale 178) so the Blender-cleaned FBX files can be imported fresh.
# Keeps textures, MI_*, M_BB_Character and IK_Manny.
eal = unreal.EditorAssetLibrary
D = "/Game/BeatBreaker/Characters"
keep_prefix = ("T_", "MI_", "M_BB_", "IK_Manny")
gone = []
for folder in [D + "/Leon", D + "/Kane", D + "/Eve", D + "/Anims", D + "/Retarget"]:
    for p in eal.list_assets(folder, recursive=True, include_folder=False):
        n = p.split(".")[-1]
        if n.startswith(keep_prefix):
            continue
        gone.append(p.split(".")[0])
# delete dependents first (retargeted anims, retargeter, rigs) then meshes, skeleton last
gone.sort(key=lambda p: (0 if "/Retarget" in p else 1 if "/Anims" in p else 3 if "Skeleton" in p else 2))
for p in gone:
    print("delete", p, eal.delete_asset(p))
