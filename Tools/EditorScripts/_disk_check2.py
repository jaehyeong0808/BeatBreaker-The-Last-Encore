# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
for n in ("MI_BB_BrushedAluminium_DummyHole", "MI_BB_Graphite_DummyHole", "MI_BB_AuxBlue_DummyHole"):
    p = "/Game/BeatBreaker/Materials/" + n
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        print("delete", n, unreal.EditorAssetLibrary.delete_asset(p))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_PrologueMessageTest")
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
print("RELOADED term cam", acts["Cam_Inspect_ArchiveTerminal"].get_actor_location(), "spot robot", acts["Spot_RehearsalRobot"].get_actor_location())
# [AI] 끝
