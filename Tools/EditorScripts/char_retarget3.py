# Step 3: batch retarget mannequin ABP_Unarmed (+ referenced anims) to the Mixamo skeleton (suffix _Mixamo)
import unreal
eal = unreal.EditorAssetLibrary
rtg = unreal.load_asset("/Game/BeatBreaker/Characters/Retarget/RTG_Manny_to_Mixamo")
manny = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
leon = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
srcs = [ar.get_asset_by_object_path("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed"),
        ar.get_asset_by_object_path("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle.MM_Idle")]
out = unreal.IKRetargetBatchOperation.duplicate_and_retarget(srcs, manny, leon, rtg, "", "", "", "_Mixamo", True, True)
print("retargeted", len(out))
for a in out:
    print("  ", a.package_name, a.asset_class_path.asset_name)
    eal.save_asset(str(a.package_name))
