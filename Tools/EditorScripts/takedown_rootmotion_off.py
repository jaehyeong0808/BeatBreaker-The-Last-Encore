# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# 2026-12-11: Leon (and Kane) hovered after the takedown: root bone is "hips", so root motion + root lock pinned the
# hips at standing height while the body lay down. The pair is authored from the meshes' origins -> play hips as is.
for p in ("/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Takedown_Victim", "/Game/BeatBreaker/Characters/Kane/Anims/Team/BB_Kane_Takedown"):
    a = unreal.load_asset(p)
    print(p.split("/")[-1], "before root_motion", a.get_editor_property("enable_root_motion"), "lock", a.get_editor_property("force_root_lock"), a.get_editor_property("root_motion_root_lock"))
    a.set_editor_property("enable_root_motion", False)
    a.set_editor_property("force_root_lock", False)
    unreal.EditorAssetLibrary.save_loaded_asset(a, False)
# [AI] 끝
