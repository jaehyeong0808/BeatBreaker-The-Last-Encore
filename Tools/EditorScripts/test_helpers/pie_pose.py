# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# pose the archive scene in PIE: Leon stand-in + Kane at their terminal marks; flashback figures staged
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
acts = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)}
AN = "/Game/BeatBreaker/Characters/Anims/"
def pose(lab, mark, anim, t, show=True):
    a = acts[lab]
    if mark:
        m = acts[mark]
        a.set_actor_location_and_rotation(m.get_actor_location(), unreal.Rotator(0, 0, m.get_actor_rotation().yaw), False, True)
    if show: a.set_actor_hidden_in_game(False)
    sk = a.get_component_by_class(unreal.SkeletalMeshComponent)
    sk.play_animation(unreal.load_asset(AN + anim), True)
    sk.set_position(t, False)
    sk.set_play_rate(0.0)
MODE = "__MODE__"
if MODE == "arch1":
    pose("Leon_CS04", "ARC_M_Leon", "Retargeted/MM_Idle_Mixamo", 1.0)
    pose("Kane_StandIn", "ARC_M_Kane", "Story/BB_Kane_PressButton", 0.8)
elif MODE == "arch2":
    pose("Leon_CS04", "ARC_M_Leon", "Story/CS03/MX_L_Talk_Explain", 3.2)
    pose("Kane_StandIn", "ARC_M_Kane", "Retargeted/MM_Idle_Mixamo", 1.0)
    for a in acts.values():
        pass
elif MODE == "fb":
    for a in unreal.GameplayStatics.get_all_actors_with_tag(w, "BBFlashback"):
        a.set_actor_hidden_in_game(False)
    acts["FB_Eve"].set_actor_hidden_in_game(True)
    pose("FB_Leon", "CS04_FB_M_LeonPanel", "Story/BB_Kane_PressButton", 0.6)
    pose("FB_Kane", "CS04_FB_M_KaneRun", "Story/BB_Kane_UrgentShout", 1.0)
elif MODE == "fb2":
    pose("FB_Leon", "CS04_FB_M_LeonPanel", "Story/CS03/MX_L_LookDown", 2.4)
print("posed", MODE)
# [AI] 끝
