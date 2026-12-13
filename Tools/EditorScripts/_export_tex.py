# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, os
# Export the kiosk ad atlases to PNG (Tools\EntranceTex\src) to see their layout.
out = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Tools", "EntranceTex", "src")
os.makedirs(out, exist_ok=True)
for p in ("/Game/Deko_MatrixDemo/City/Textures/T_StandingSignAd_A01_C", "/Game/Deko_MatrixDemo/City/Textures/T_StandingSignAd_A02_C"):
    t = unreal.load_asset(p)
    if not t:
        r = unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_package_name  # noqa
        print("not found", p)
        continue
    task = unreal.AssetExportTask()
    task.object = t
    task.filename = os.path.join(out, t.get_name() + ".png")
    task.automated = True
    task.replace_identical = True
    task.prompt = False
    ok = unreal.Exporter.run_asset_export_task(task)
    print("export", t.get_name(), ok, task.filename)
# [AI] 끝
