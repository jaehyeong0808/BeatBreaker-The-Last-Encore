# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, os
# Which /Game packages the game really needs: start from everything in BeatBreaker + BB_Layout + paths named in C++/Config,
# follow hard + soft package dependencies. Writes Saved\pack_list.txt (one package per line) and prints sizes per top folder.
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ROOT_DIRS = ["/Game/BeatBreaker", "/Game/BB_Layout"]
ROOT_PKGS = ["/Game/Variant_Combat/VFX/NS_Damage", "/Game/Variant_Combat/Blueprints/BP_CameraShake_Hit_Enemy",
             "/Game/Variant_Combat/Blueprints/BP_CameraShake_Hit_Player", "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode",
             "/Game/ThirdPerson/Lvl_ThirdPerson"]
todo = set(ROOT_PKGS)
for d in ROOT_DIRS:
    for a in ar.get_assets_by_path(d, recursive=True):
        todo.add(str(a.package_name))
opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True,
                                             include_searchable_names=False, include_soft_management_references=False,
                                             include_hard_management_references=False)
seen = set()
while todo:
    p = todo.pop()
    if p in seen:
        continue
    seen.add(p)
    for d in ar.get_dependencies(p, opt) or []:
        d = str(d)
        if d.startswith("/Game/") and d not in seen:
            todo.add(d)
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
tot, by = 0, {}
lines = []
for p in sorted(seen):
    rel = p[len("/Game/"):]
    for ext in (".uasset", ".umap"):
        f = os.path.join(proj, rel + ext)
        if os.path.exists(f):
            sz = os.path.getsize(f)
            ub = f[:-len(ext)] + ".ubulk"
            if os.path.exists(ub):
                sz += os.path.getsize(ub)
            tot += sz
            top = rel.split("/")[0]
            by[top] = by.get(top, 0) + sz
            lines.append(p)
            break
open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "pack_list.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("packages", len(lines), "total MB %.0f" % (tot / 1048576.0))
for k, v in sorted(by.items(), key=lambda t: -t[1]):
    print("  %-30s %8.0f MB" % (k, v / 1048576.0))
# [AI] 끝
