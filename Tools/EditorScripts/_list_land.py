# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eal = unreal.EditorAssetLibrary
for D in ["/Game/BeatBreaker/Characters/Anims/Retargeted/BS_Idle_Walk_Run_Mixamo", "/Game/BS_Idle_Walk_Run_Mixamo"]:
    a = unreal.load_asset(D)
    try:
        s = a.get_editor_property("sample_data")
        print(D, "samples", [(x.get_editor_property("animation").get_path_name() if x.get_editor_property("animation") else None) for x in s])
    except Exception as e:
        print(D, "err", e)
# [AI] 끝
