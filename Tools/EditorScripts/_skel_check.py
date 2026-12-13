# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eal = unreal.EditorAssetLibrary
names = {}
for p in eal.list_assets("/Game/BeatBreaker/Characters", recursive=True, include_folder=False):
    names[p.split(".")[-1]] = p
print("LIST", len(names), list(names.items())[:3])
for m in ("leon", "kane", "eve"):
    if m in names:
        sm = unreal.load_asset(names[m])
        print("MESH", m, sm.get_editor_property("skeleton").get_path_name())
for a in ("MM_Attack_01_Mixamo", "MM_Attack_02_Mixamo", "MM_Attack_03_Mixamo", "MM_Dash_Mixamo", "MM_HitReact_Front_Lgt_01_Mixamo", "H2H_PunchCombo03_Mixamo",
          "H2H_Kick02_Mixamo", "H2H_Idle_Mixamo", "Mma_Kick", "MM_Idle_Mixamo", "TalkGesture_Dramatic02_Mixamo", "MM_ChargedAttack_Mixamo", "Paired_PushShove_Att_Mixamo"):
    if a in names:
        an = unreal.load_asset(names[a])
        print("ANIM", a, an.get_editor_property("skeleton").get_path_name() if an.get_editor_property("skeleton") else None, names[a])
    else:
        print("ANIM", a, "MISSING")
# [AI] 끝
