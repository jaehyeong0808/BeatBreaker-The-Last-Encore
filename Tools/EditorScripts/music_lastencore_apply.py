import unreal, os
# 2026-12-06: lobby BGM, the phone's song and the ending credits now use Exhilarate (the finale song), so the melody
# heard first is the one completed at the end. Run after music_lastencore_make (Blender). Re-runnable.
#  - SW_Lobby_LastEncoreLoop (bars 88-95, muffled, looping) <- Tools\Music_wav\LastEncore\Lobby_LastEncoreLoop.wav
#    played by Act_LobbyBGM (new, L_B_Lobby): trigger "lobby_entered" (set by Director_Lobby), fades on "hall_entered".
#  - /Game/BeatBreaker/Prologue/Audio/S_LastEncore_Test re-imported from LastEncore_Phone.wav (same asset name, the
#    phone widget loads it by path). Old asset backed up in Saved\Backup_20261206_music_exhilarate.
#  - Act_Epilogue (credits): SW_Exhilarate from the top (the finished song), was EDM Detection Mode 209.57 s.
root = unreal.Paths.project_dir()
src = os.path.join(root, "Tools", "Music_wav", "LastEncore")
tasks = []
for path, dest, name in ((os.path.join(src, "Lobby_LastEncoreLoop.wav"), "/Game/BeatBreaker/Audio/Music", "SW_Lobby_LastEncoreLoop"),
                         (os.path.join(src, "LastEncore_Phone.wav"), "/Game/BeatBreaker/Prologue/Audio", "S_LastEncore_Test")):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", path)
    t.set_editor_property("destination_path", dest)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
loop = unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_Lobby_LastEncoreLoop")
loop.set_editor_property("looping", True)
unreal.EditorAssetLibrary.save_loaded_asset(loop, False)
phone = unreal.load_asset("/Game/BeatBreaker/Prologue/Audio/S_LastEncore_Test")
print("lobby loop %.2fs looping %s | phone %.2fs" % (loop.get_editor_property("duration"), loop.get_editor_property("looping"), phone.get_editor_property("duration")))

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
EXH = unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_Exhilarate")

d = acts["Director_Lobby"]
d.modify()
flags = [str(f) for f in d.get_editor_property("start_flags")]
if "lobby_entered" not in flags:
    flags.append("lobby_entered")
d.set_editor_property("start_flags", flags)

# 29장: the lobby has no music any more (the loop moved to the title screen, lobby_bgm_off.py) - set True to bring it back.
LOBBY_BGM = False
act = acts.get("Act_LobbyBGM") if LOBBY_BGM else None
if LOBBY_BGM and not act:
    les.set_current_level_by_name("L_B_Lobby")
    act = eas.spawn_actor_from_class(unreal.BBFlagAction, unreal.Vector(4940, 0, 420), unreal.Rotator(0, 0, 0))
    act.set_actor_label("Act_LobbyBGM")
if act:
    act.modify()
    act.set_editor_property("trigger_flag", "lobby_entered")
    act.set_editor_property("music", loop)
    act.set_editor_property("music_volume", 0.3)
    act.set_editor_property("music_start_time", 0.0)
    act.set_editor_property("music_stop_flag", "hall_entered")

ep = acts["Act_Epilogue"]
ep.modify()
ep.set_editor_property("music", EXH)
ep.set_editor_property("music_start_time", 0.0)
ep.set_editor_property("music_volume", 0.55)

les.save_all_dirty_levels()
print("Director_Lobby start_flags", [str(f) for f in d.get_editor_property("start_flags")])
if act:
    print("Act_LobbyBGM", act.get_outer().get_outer().get_name(), act.get_editor_property("trigger_flag"), act.get_editor_property("music").get_name(), act.get_editor_property("music_stop_flag"))
print("Act_Epilogue", ep.get_editor_property("music").get_name(), ep.get_editor_property("music_start_time"))
# What still uses EDM Detection Mode?
for a in eas.get_all_level_actors():
    for p in ("music",):
        try:
            v = a.get_editor_property(p)
        except Exception:
            continue
        if v and "EDM" in v.get_name():
            print("STILL EDM:", a.get_actor_label())
    if a.get_class().get_name() == "BBBeatFight":
        print("fight", a.get_actor_label(), [s.get_editor_property("music").get_name() if s.get_editor_property("music") else None for s in a.get_editor_property("sections")])
