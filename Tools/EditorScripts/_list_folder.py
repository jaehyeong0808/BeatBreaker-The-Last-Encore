import unreal
FOLDER = "/Game/AbandonedPowerPlant/Assets/Doors"
for p in unreal.EditorAssetLibrary.list_assets(FOLDER, recursive=True):
    print(p)
