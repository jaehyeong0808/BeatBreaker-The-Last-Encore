# Story animations with the real character models (needs BBFlagAction AnimActor / PlayerAnim, C++ 2026-12-04).
#  - Kane fight (kane_fight_start): Kane loops the MMA kick.
#  - Kane defeated: Leon steps in front of Kane and does one finishing kick, Kane goes back to idle.
#  - Final performance (final_play): Leon dances hip hop at stage centre facing the hall until finale_done.
# Run with L_B loaded (pie loadB), after the story2/story3 placement scripts and char_swap_standins.
# Re-runnable: rebuilds the "StoryAnims" outliner folder and re-sets the properties on the existing actions.
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
FOLDER = "StoryAnims"
V = unreal.Vector
A = "/Game/BeatBreaker/Characters/Anims/"
KICK = unreal.load_asset(A + "Mma_Kick")
DANCE = unreal.load_asset(A + "Hip_Hop_Dancing")
IDLE = unreal.load_asset(A + "Retargeted/MM_Idle_Mixamo")

les.set_current_level_by_name("L_E_Backstage")
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
def find(label):
    a = acts.get(label)
    if not a:
        raise RuntimeError("missing actor " + label)
    return a

def spawn(cls, label, loc, yaw=0.0):
    a = eas.spawn_actor_from_class(cls, loc, unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a

def setp(a, **kw):
    for k, v in kw.items():
        a.set_editor_property(k, v)
    return a

kane = find("Kane_StandIn")

# Kane fight: kick loop at TP_KaneFight (Kane faces yaw 165 there).
setp(find("Act_KanePush"), anim_actor=kane, actor_anim=KICK, actor_anim_loop=True)

# Finisher: Leon 140 cm in front of Kane, facing him (yaw -15), one kick (~2 s). Kane stops kicking at once.
tp_fin = spawn(unreal.TargetPoint, "TP_LionFinisher", V(10015, -1484, 190), -15)
setp(spawn(unreal.BBFlagAction, "Act_KaneFinisher", V(10050, -1450, 300)),
     trigger_flag="kane_defeated", player_target=tp_fin,
     anim_actor=kane, actor_anim=IDLE, actor_anim_loop=True,
     player_anim=KICK, player_anim_loop=False)
setp(find("Act_KaneDefeated"), delay=2.4)   # lines start after the finishing kick

# Final performance: Leon dances at TP_RionFinal (facing the hall) until the last beat.
setp(find("Act_Final"), player_anim=DANCE, player_anim_loop=True, player_anim_stop_flag="finale_done")

les.save_all_dirty_levels()
print("story anims set; finisher", tp_fin.get_actor_location())
