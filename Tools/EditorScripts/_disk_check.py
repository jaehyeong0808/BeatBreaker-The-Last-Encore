# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_PrologueMessageTest")
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
print("term cam", acts["Cam_Inspect_ArchiveTerminal"].get_actor_location())
print("spot robot", acts["Spot_RehearsalRobot"].get_actor_location())
smc = acts["BB_02___Fittings_and_signage_001"].get_component_by_class(unreal.StaticMeshComponent)
print("slots", [m.get_name() for m in smc.get_materials()][2:5])
l = acts["Spot_ArchiveTerminal"].get_editor_property("lines")
print("term line0 shot", l[0].get_editor_property("shot").get_actor_label() if l[0].get_editor_property("shot") else None)
# [AI] 끝
