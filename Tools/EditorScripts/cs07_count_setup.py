# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# (2026-12-13) Rehearsal start (flow file 9, lines 410-426), after cutscene 07:
#  - Kane's count-in is SHOWN: Fight_Eve holds FightEve_Cam_Count on Kane during the 1-2-3-4, he clicks his sticks over his
#    head (MX_K_SitHighClap, timed by BBBeatFight so the hits land on the beats) with a real drumstick click on each beat
#    (SW_BB_StickCount, cut from Big Sound Bank "Drumsticks #4", CC0), then goes back to drumming on START.
#  - Eve's "좋아. 첫 번째 기록이 맞아 들어가고 있어." waits for the player's first hit or dodge of section 1 (flag
#    eve_s1_first, set by the section's FlagOnFirstProgress) instead of playing as the music starts.
#  - The narration line "(케인이 드럼 스틱을 네 번 맞대며 박자를 센다…)" leaves Act_RehearsalStart: the count is on screen now.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
V = unreal.Vector

kane = A["Kane_StandIn"]
th = A["TP_KaneDrums"].get_actor_location()          # throne (riser z 147)
cam = A.get("FightEve_Cam_Count")
pos = V(th.x - 313.0, th.y - 65.0, 350.0)     # front, above the cymbals: face between hits, sticks crossing over his head on the hits
look = V(th.x, th.y, 272.0)
if cam is None:
    cam = eas.spawn_actor_from_class(unreal.CameraActor, pos, unreal.Rotator())
    cam.set_actor_label("FightEve_Cam_Count")
    cam.set_folder_path("Story/CS07")
cam.set_actor_location(pos, False, False)
cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, look), False)
cc = cam.camera_component
cc.set_editor_property("field_of_view", 34.0)
cc.set_editor_property("constrain_aspect_ratio", False)

f = A["Fight_Eve"]
f.set_editor_property("count_shot", cam)
f.set_editor_property("count_actor", kane)
f.set_editor_property("count_anim", unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Story/CS07/MX_K_SitHighClap"))
f.set_editor_property("count_anim_first_hit", 0.483)      # claps at 0.483 0.850 1.167 1.550 s (measured)
f.set_editor_property("count_anim_hit_period", 0.356)
f.set_editor_property("count_actor_after", unreal.load_asset("/Game/BeatBreaker/Characters/Anims/BB_Kane_DrumSit"))
f.set_editor_property("count_click", unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_StickCount"))
f.set_editor_property("count_click_volume", 1.0)
secs = f.get_editor_property("sections")
secs[0].set_editor_property("flag_on_first_progress", "eve_s1_first")
f.set_editor_property("sections", secs)

e1 = A["Act_EveS1"]
e1.set_editor_property("trigger_flag", "eve_s1_first")
e1.set_editor_property("delay", 0.9)                    # the blue hit light and effect land first, then her line

rs = A["Act_RehearsalStart"]
ls = [l for l in rs.get_editor_property("lines") if "네 번 맞대며" not in str(l.get_editor_property("text"))]
rs.set_editor_property("lines", ls)

les.save_current_level()
print("count shot", cam.get_actor_location(), "lines in RehearsalStart", len(ls), "EveS1 lock", e1.get_editor_property("lock_player") if True else "")
# [AI] 끝
