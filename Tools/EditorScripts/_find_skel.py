# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# All skeletal meshes in /Game with their skeleton + anim sequences per skeleton -> Saved\skel_list.txt
ar = unreal.AssetRegistryHelpers.get_asset_registry()
out = []
f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")], recursive_paths=True, package_paths=["/Game"])
for d in ar.get_assets(f):
    sk = d.get_tag_value("Skeleton")
    out.append("MESH %s  skel=%s" % (d.package_name, sk))
f2 = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "AnimSequence")], recursive_paths=True, package_paths=["/Game"])
by = {}
for d in ar.get_assets(f2):
    sk = str(d.get_tag_value("Skeleton"))
    by.setdefault(sk, []).append(str(d.package_name))
for sk, lst in by.items():
    out.append("SKEL %s : %d anims" % (sk, len(lst)))
    for p in sorted(lst):
        if "Mannequin" in sk or "Robot" in p or "robot" in p:
            out.append("    " + p)
open(unreal.Paths.project_saved_dir() + "skel_list.txt", "w", encoding="utf-8").write("\n".join(out))
print("SKEL", len(out))
# [AI] 끝
