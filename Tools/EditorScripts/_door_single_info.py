# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
for p in ["/Game/AbandonedPowerPlant/Assets/Doors/SM_Door_Single_01", "/Game/AbandonedPowerPlant/Assets/Doors/SM_Door_01",
          "/Game/AbandonedPowerPlant/Assets/Doors/SM_Door_02", "/Game/AbandonedPowerPlant/Assets/Doors/SM_Door_03"]:
    sm = unreal.load_asset(p)
    bb = sm.get_bounding_box()
    mats = [m.material_interface.get_path_name() if m.material_interface else None for m in sm.static_materials]
    print(p.split("/")[-1], bb.min, bb.max, mats)
# [AI] 끝
