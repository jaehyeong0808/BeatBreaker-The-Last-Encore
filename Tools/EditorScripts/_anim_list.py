# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# List anim sequences (path, skeleton, length) filtered by name keywords; plus the opponents' skeletons.
KEYS = ["walk", "run", "strafe", "jog", "idle", "stance", "kick", "counter", "uppercut", "combat", "punch", "roundhouse"]
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "AnimSequence"))
rows = []
for a in assets:
    n = str(a.asset_name).lower()
    if any(k in n for k in KEYS):
        sk = a.get_tag_value("Skeleton") or ""
        rows.append((str(a.package_name), sk.split(".")[-1].strip("'")))
rows.sort()
for p, s in rows:
    print(p, "|", s)
print("total", len(rows))
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight):
    for key in ["opponent", "partner"]:
        o = a.get_editor_property(key)
        if o:
            m = o.get_component_by_class(unreal.SkeletalMeshComponent)
            sm = m.get_editor_property("skeletal_mesh_asset")
            print(a.get_actor_label(), key, o.get_actor_label(), sm.get_path_name() if sm else None,
                  sm.get_editor_property("skeleton").get_path_name() if sm else None, m.get_editor_property("relative_location"), m.get_editor_property("relative_rotation"), m.get_editor_property("relative_scale3d"))
# [AI] 끝
