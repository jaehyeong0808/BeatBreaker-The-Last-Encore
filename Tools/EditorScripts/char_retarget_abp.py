# Step 3 (redo): batch retarget ABP_Unarmed + all anims it uses to the Mixamo skeleton, then put them in Anims/Retargeted.
# Batch output always lands in /Game root; old copies in Retargeted are deleted first so the moved set keeps consistent references.
# Run with a map loaded that does not use these anims (e.g. the startup map). Afterwards re-run char_swap_standins (with L_B loaded)
# and char_player_leon.
import unreal
eal = unreal.EditorAssetLibrary
DEST = "/Game/BeatBreaker/Characters/Anims/Retargeted"
rtg = unreal.load_asset("/Game/BeatBreaker/Characters/Retarget/RTG_Manny_to_Mixamo")
manny = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
leon = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
srcs = [ar.get_asset_by_object_path("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed")]
out = unreal.IKRetargetBatchOperation.duplicate_and_retarget(srcs, manny, leon, rtg, "", "", "", "_Mixamo", True, True)
names = sorted(set(str(a.package_name).split("/")[-1] for a in out))
root = [p.split(".")[0] for p in eal.list_assets("/Game", recursive=False, include_folder=False)]
print("batch returned", len(out), "root now", [p.split("/")[-1] for p in root])
for p in root:
    n = p.split("/")[-1]
    if not n.endswith("_Mixamo"):
        continue
    eal.save_asset(p)
    old = DEST + "/" + n
    if eal.does_asset_exist(old):
        print("  delete old", n, eal.delete_asset(old))
for p in root:
    n = p.split("/")[-1]
    if n.endswith("_Mixamo"):
        print("  move", n, eal.rename_asset(p, DEST + "/" + n))
abp = unreal.load_asset(DEST + "/ABP_Unarmed_Mixamo")
if abp:
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
eal.save_directory(DEST)
print("left in root:", eal.list_assets("/Game", recursive=False, include_folder=False))
