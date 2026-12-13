import unreal
for p in ["/Game/AbandonedPowerPlant/Assets/Doors/SM_Door_Single_01", "/Game/AbandonedPowerPlant/Assets/Doors/SM_Door_01",
          "/Game/AbandonedPowerPlant/Assets/Doors/SM_Door_02", "/Game/AbandonedPowerPlant/Assets/Doors/SM_Door_03"]:
    sm = unreal.load_asset(p)
    bb = sm.get_bounding_box()
    mats = [m.material_interface.get_path_name() if m.material_interface else None for m in sm.static_materials]
    print(p.split("/")[-1], bb.min, bb.max, mats)
