import unreal
m = unreal.load_asset("/Game/BeatBreaker/Posters/Entrance/MI_Poster_KainHiatus")
unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(m, "Glow", 0.35)
unreal.EditorAssetLibrary.save_loaded_asset(m, False)
print("ok")