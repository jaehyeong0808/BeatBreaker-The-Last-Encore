# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# (2026-12-07 home) User feedback on the 12-06/07 team anims:
#  - counter (right-click) back to the earlier Mma_Kick (hit 0.967)
#  - stance back to H2H_Idle_Mixamo (the team CombatIdle floats about 4 cm over the floor)
# Plus: Eve's keyboard spot faces the new (turned) keyboard. Saves L_E_Backstage.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
kick = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Mma_Kick")
idle = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Fight/H2H_Idle_Mixamo")
assert kick and idle
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight):
    a.set_editor_property("player_counter", kick)
    a.set_editor_property("player_counter_hit", 0.967)
    a.set_editor_property("player_stance", idle)
    print(a.get_actor_label(), "counter", a.get_editor_property("player_counter").get_name(), a.get_editor_property("player_counter_hit"),
          "stance", a.get_editor_property("player_stance").get_name())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() in ("TP_EveWork", "Eve_StandIn"):
        r = a.get_actor_rotation()
        a.set_actor_rotation(unreal.Rotator(pitch=0.0, yaw=90.0, roll=0.0), False)
        print(a.get_actor_label(), "yaw", r.yaw, "->", a.get_actor_rotation().yaw)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("saved", les.save_current_level())
# [AI] 끝
