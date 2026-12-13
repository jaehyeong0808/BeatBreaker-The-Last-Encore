# Move retargeted *_Mixamo assets from /Game root into the characters folder (references fixed by rename)
import unreal
eal = unreal.EditorAssetLibrary
dest = "/Game/BeatBreaker/Characters/Anims/Retargeted"
names = [n.split(".")[0].split("/")[-1] for n in eal.list_assets("/Game", recursive=False, include_folder=False)]
moved = 0
for n in names:
    if n.endswith("_Mixamo"):
        ok = eal.rename_asset("/Game/" + n, dest + "/" + n)
        moved += ok
print("moved", moved)
eal.save_directory(dest)
bs = unreal.load_asset(dest + "/BS_Idle_Walk_Run_Mixamo")
for p in ["blend_parameters"]:
    try:
        print(p, bs.get_editor_property(p))
    except Exception as e:
        print("err", e)
print("skeleton:", bs.get_editor_property("skeleton").get_name())
