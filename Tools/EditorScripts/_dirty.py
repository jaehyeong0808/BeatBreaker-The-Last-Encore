import unreal
L = unreal.EditorLoadingAndSavingUtils
print("dirty maps", [p.get_name() for p in L.get_dirty_map_packages()])
print("dirty content", [p.get_name() for p in L.get_dirty_content_packages()])