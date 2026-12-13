import unreal
# 2026-12-05 (user feedback: "메인 무대에 이브가 없다 / 좌석이 없다 / 이브랑 싸우네? / 어렵고 스킬을 못 피한다 / 음악이 박자를 안 탄다")
#  1. Eve (and Kane at the drums) are on stage as soon as the live link ends (livelink_done), not only after the
#     stair trigger (shortcut_lights) - a player who came another way found an empty stage.
#  2. Objective markers (BBObjectiveMarker): "이브" over Eve until the stage centre is reached, then the start device.
#  3. L_CD_Hall (hall seats) is an always-loaded sublevel of L_E, so playing L_E directly shows the hall too.
#     (When L_B is the persistent world it streams L_E and L_CD itself; nested sublevels are ignored there.)
#  4. Fight_Eve follows the flow: a rehearsal with a stage partner - patterns per section as in the flow, no chained
#     moves, 2 extra beats of rest after each move, smaller zone that does not follow Leon, Eve "receives" blows,
#     Kane's drums laid over the song (kick -> + snare -> + hats), "START!" instead of "BREAK!".
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
FM = unreal.BBFightMove
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
eve = acts["Eve_StandIn"]

# 1. stage cast
sc = acts["Act_StageCast"]
sc.set_editor_property("trigger_flag", "livelink_done")
sc.set_editor_property("delay", 0.3)
acts["Act_KaneLeaves"].set_editor_property("hide_actors", [])   # StageCast moves Kane to the drums (and shows him)


# 2. markers
def marker(label, loc, show, hide, text, follow=None, z=210.0, within=350.0):
    m = acts.get(label)
    if m is None:
        m = eas.spawn_actor_from_class(unreal.BBObjectiveMarker, loc)
        m.set_actor_label(label)
    m.set_actor_location(loc, False, False)
    m.set_folder_path("Story/Markers")
    m.set_editor_property("show_flag", show)
    m.set_editor_property("hide_flag", hide)
    m.set_editor_property("label", text)
    m.set_editor_property("follow_actor", follow)
    m.set_editor_property("follow_z_offset", z)
    m.set_editor_property("hide_within", within)
    return m


marker("Goal_MeetEve", eve.get_actor_location(), "livelink_done", "stage_center_reached", "이브", follow=eve, within=420.0)
start = acts["Spot_RehearsalStart"].get_actor_location()
marker("Goal_RehearsalStart", start + unreal.Vector(0, 0, 120), "reunion_done", "rehearsal_start", "리허설 시작", within=260.0)

# 4. Eve's rehearsal
fe = acts["Fight_Eve"]
# NOTE: iterating the returned array gives struct copies - edit secs[i] and write it back by index (fixed 2026-12-05;
# the first run of this script left the sections unchanged).
secs = list(fe.get_editor_property("sections"))
PAT = [[FM.STRIKE, FM.STRIKE, FM.DOUBLE],
       [FM.STRIKE, FM.SHOCKWAVE, FM.TELEPORT, FM.ZONE],
       [FM.DOUBLE, FM.SHOCKWAVE, FM.TELEPORT, FM.STRIKE, FM.ZONE]]
DRUM = [(1, 0.45), (2, 0.55), (3, 0.6)]
for i in range(len(secs)):
    s = secs[i]
    s.set_editor_property("pattern", PAT[i])
    s.set_editor_property("chain", False)
    s.set_editor_property("drum_layer", DRUM[i][0])
    s.set_editor_property("drum_volume", DRUM[i][1])
    secs[i] = s
fe.modify()
fe.set_editor_property("sections", secs)
fe.set_editor_property("extra_gap_beats", 2.0)
fe.set_editor_property("zone_radius", 300.0)
fe.set_editor_property("opponent_receive", unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Fight/MM_HitReact_Front_Lgt_01_Mixamo"))
fe.set_editor_property("opponent_receive_rate", 1.3)
fe.set_editor_property("go_text", "START!")
for k in ("Kick", "Snare", "Hat"):
    fe.set_editor_property("drum_" + k.lower(), unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_Drum" + k))

# 3. hall as a sublevel of L_E
names = [l.get_outer().get_name() for l in unreal.EditorLevelUtils.get_levels(w)]
if "L_CD_Hall" not in names:
    unreal.EditorLevelUtils.add_level_to_world(w, "/Game/BeatBreaker/Maps/L_CD_Hall", unreal.LevelStreamingAlwaysLoaded)
les.set_current_level_by_name("L_E_Backstage")
les.save_all_dirty_levels()
print("EVEFIX levels", [l.get_outer().get_name() for l in unreal.EditorLevelUtils.get_levels(w)],
      "markers", [a.get_actor_label() for a in eas.get_all_level_actors() if isinstance(a, unreal.BBObjectiveMarker)])
