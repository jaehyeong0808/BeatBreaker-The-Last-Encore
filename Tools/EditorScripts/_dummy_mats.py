# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
for p in ("/Game/BB_Layout/BB_Backstage_Layout/Materials/Brushed_aluminium", "/Game/BB_Layout/BB_Backstage_Layout/Materials/Graphite___powder_coated_steel", "/Game/BB_Layout/BB_Backstage_Layout/Materials/BB___Auxiliary_blue", "/Game/BeatBreaker/Materials/MI_BB_CRTBackground_Hole"):
    m = unreal.load_asset(p)
    par = m.get_editor_property("parent")
    bpo = m.get_editor_property("base_property_overrides")
    base = m.get_base_material()
    print(p.split("/")[-1], "| parent", par.get_path_name(), "| base", base.get_name(), "two_sided(base)", base.get_editor_property("two_sided"), "| ovr", bpo.get_editor_property("override_two_sided"), bpo.get_editor_property("two_sided"))
# [AI] 끝
