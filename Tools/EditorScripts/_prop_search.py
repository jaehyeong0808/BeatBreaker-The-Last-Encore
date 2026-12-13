# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "StaticMesh")], package_paths=["/Game"], recursive_paths=True)
keys = ("fence", "barrier", "barricade", "cone", "construct", "hoard", "jersey", "pallet", "barrel", "crate", "dumpster", "container", "plywood", "sandbag", "pipe", "brick", "tarp", "scaffold", "trash", "bin", "sign", "rubble", "debris", "concrete", "box", "cable", "light")
hits = {}
for a in ar.get_assets(f):
    n = str(a.asset_name); p = str(a.package_path)
    for k in keys:
        if k in n.lower():
            hits.setdefault(k, []).append(p + "/" + n); break
for k in keys:
    if k in hits:
        print("==", k, len(hits[k]))
        for x in hits[k][:14]: print("   ", x)
# [AI] 끝
