# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# Door push pass (2026-12-04): L_B HallDoor_Auto opens only when Leon is right at the door and he pushes it open.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
push = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Retargeted/Paired_PushShove_Att_Mixamo")
if not push:
    for p in unreal.EditorAssetLibrary.list_assets("/Game/BeatBreaker", recursive=True, include_folder=False):
        if p.split(".")[-1] == "Paired_PushShove_Att_Mixamo":
            push = unreal.load_asset(p)
print("push anim", push)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "HallDoor_Auto":
        a.set_editor_property("push_anim", push)
        a.set_editor_property("push_contact", 0.33)
        a.set_editor_property("trigger_extent", unreal.Vector(95.0, 220.0, 150.0))
        try:
            a.get_component_by_class(unreal.BoxComponent).set_box_extent(unreal.Vector(95.0, 220.0, 150.0))
        except Exception as e:
            print("box", e)
        print("HallDoor_Auto set")
les.save_all_dirty_levels()
# [AI] 끝
