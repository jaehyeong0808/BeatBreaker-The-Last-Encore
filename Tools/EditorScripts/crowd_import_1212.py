# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# (2026-12-12 feedback 6, user: "관객들이 언리얼 기본 모델인데 에셋을 찾아서 넣어줘")
# Imports the crowd characters for the accident flashback: Quaternius (CC0, poly.pizza), casual clothes,
# each glb carries its own Run / Idle clips -> no retargeting needed.
#   Tools/Reference/Crowd_Quaternius/Crowd_*.glb (poly.pizza originals) -> bl_crowd_convert (Blender: removes a stray
#   2 m sphere mesh every file carries, keeps Run / Idle) -> clean/Crowd_*.glb -> /Game/BeatBreaker/Story/Collapse1212/Crowd2/<name>/
#   (Crowd/ = the first import with the sphere merged in: unused)
# Re-runnable: skips a character whose folder already has a skeletal mesh.
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
SRC = "C:/UE/BeatBreaker_1210_test/Asset_Test/Tools/Reference/Crowd_Quaternius/clean/"
DST = "/Game/BeatBreaker/Story/Collapse1212/Crowd2"
NAMES = ["CasualMan", "CasualWoman", "Hoodie", "Punk", "Woman2"]
ar = unreal.AssetRegistryHelpers.get_asset_registry()


def assets_in(path):
    return [str(p) for p in eal.list_assets(path, recursive=True, include_folder=False)]


tasks = []
for n in NAMES:
    d = DST + "/" + n
    have = [p for p in assets_in(d) if unreal.EditorAssetLibrary.find_asset_data(p).asset_class_path.asset_name == "SkeletalMesh"] if eal.does_directory_exist(d) else []
    if have:
        print("keep", n)
        continue
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", SRC + "Crowd_" + n + ".glb")
    t.set_editor_property("destination_path", d)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
if tasks:
    at.import_asset_tasks(tasks)
for n in NAMES:
    d = DST + "/" + n
    for p in assets_in(d):
        ad = eal.find_asset_data(p)
        cls = str(ad.asset_class_path.asset_name)
        if cls in ("SkeletalMesh", "Skeleton", "AnimSequence"):
            extra = ""
            if cls == "AnimSequence":
                a = ad.get_asset()
                extra = "%.2fs" % a.get_play_length()
            if cls == "SkeletalMesh":
                m = ad.get_asset()
                b = m.get_bounds()
                extra = "box %s mats %d" % (b.box_extent, len(m.materials))
            print(n, cls, p.split("/")[-1].split(".")[0], extra)
# [AI] 끝
