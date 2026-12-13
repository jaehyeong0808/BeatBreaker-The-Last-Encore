# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
mel = unreal.MaterialEditingLibrary
for p in ("/Game/Factory_Pack_V1/Materials/Instance/MI_Dirt_1_Inst", "/Game/AbandonedPowerPlant/Assets/Floor/MI_Rubble", "/Game/AbandonedPowerPlant/Assets/Floor/MI_ConcreteFloor", "/Game/BB_Layout/BB_Backstage_Layout/Materials/Dust_and_rubble"):
    m = unreal.load_asset(p)
    try:
        print(p.split("/")[-1], "parent", m.get_editor_property("parent").get_name() if isinstance(m, unreal.MaterialInstance) else "-",
              "scalars", [str(x) for x in mel.get_scalar_parameter_names(m)], "tex", [str(x) for x in mel.get_texture_parameter_names(m)])
    except Exception as e:
        print(p, e)
# [AI] 끝
