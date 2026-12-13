# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Which skeleton / length do the candidate fight + door animations use?
paths = [
    "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_01",
    "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_02",
    "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_03",
    "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_ChargedAttack",
    "/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Dash",
    "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Lgt_01",
    "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Hvy_01",
    "/Game/RamsterZ_FreeAnims_Volume1/AnimationSequence/H2H/H2H_PunchCombo01",
    "/Game/RamsterZ_FreeAnims_Volume1/AnimationSequence/H2H/H2H_Kick01",
    "/Game/RamsterZ_FreeAnims_Volume1/AnimationSequence/H2H/H2H_Idle",
    "/Game/RamsterZ_FreeAnims_Volume1/AnimationSequence/Paired/Paired_PushShove_Att",
    "/Game/RamsterZ_FreeAnims_Volume1/AnimationSequence/TalkGesture/TalkGesture_Dramatic01",
    "/Game/Variant_Combat/Anims/AM_ComboAttack",
]
for p in paths:
    a = unreal.load_asset(p)
    if not a:
        print("missing", p); continue
    sk = a.get_editor_property("skeleton") if hasattr(a, "get_editor_property") else None
    ln = a.get_play_length() if hasattr(a, "get_play_length") else -1
    print("%-48s %-28s len %.3f skel %s" % (p.split("/")[-1], type(a).__name__, ln, sk.get_path_name() if sk else None))
ns = unreal.load_asset("/Game/Variant_Combat/VFX/NS_Damage")
print("NS_Damage", ns)
# [AI] 끝
