import unreal
eal = unreal.EditorAssetLibrary
for D in ["/Game/BeatBreaker/Characters/Anims/Retargeted/BS_Idle_Walk_Run_Mixamo", "/Game/BS_Idle_Walk_Run_Mixamo"]:
    a = unreal.load_asset(D)
    try:
        s = a.get_editor_property("sample_data")
        print(D, "samples", [(x.get_editor_property("animation").get_path_name() if x.get_editor_property("animation") else None) for x in s])
    except Exception as e:
        print(D, "err", e)
