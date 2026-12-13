# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# L_A: the entrance level door pushes its real door mesh open (BBLevelDoor enter sequence).
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
push = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Fight/Paired_PushShove_Att_Mixamo")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "Door_ToLobby":
        a.set_editor_property("push_anim", push)
        d = a.get_editor_property("door_mesh")
        o, e = d.get_actor_bounds(False)
        print("door bounds", o, e, "rot", d.get_actor_rotation())
        print("door_to_lobby set")
les.save_all_dirty_levels()
# [AI] 끝
