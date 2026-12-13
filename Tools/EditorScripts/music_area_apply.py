import unreal, os
# (2026-12-12, user: "처음부터 아무 음악이 없어 ... 장소마다 분위기에 맞춰서 음악을 찾아서 넣어줘 / 컷씬 자막이 나올때는 소리가 조금 작아졌으면")
# 1) imports the looping area tracks made by music_area_make (Tools\Music_wav\Area\*.wav, Kevin MacLeod, CC BY 4.0)
# 2) sound class SC_BB_Music on every music wave + sound mix MIX_BB_Dialogue (music x0.5 while cutscene lines are up;
#    pushed / popped by UBBStorySubsystem::TickMusic)
# 3) one BBAreaMusic actor per level ("AreaMusic") with the table below. Re-runnable.
MUSIC = "/Game/BeatBreaker/Audio/Music"
AUDIO = "/Game/BeatBreaker/Audio"
DUCK = 0.5
VOL = 0.45
TRACKS = ["Area_UnwrittenReturn", "Area_Spellbound", "Area_LightlessDawn", "Area_DreamsBecomeReal"]
LEVELS = {
    # entrance plaza: after the phone (title_done), mysterious, a little melancholic
    "/Game/BeatBreaker/Maps/L_A_EntrancePlaza": [("title_done", "None", "Area_UnwrittenReturn", VOL)],
    # dark lobby and the empty hall: one track that runs on from the lobby into the hall
    "/Game/BeatBreaker/Maps/L_B_Lobby": [("None", "None", "Area_Spellbound", VOL)],
    "/Game/BeatBreaker/Maps/L_CD_Hall": [("None", "None", "Area_Spellbound", VOL)],
    # backstage / corridors / archive door (investigation) -> after Kane: archive records, live link, reunion with Eve
    # (somber) -> silent from the rehearsal on (Eve fight, record, reconciliation and finale have their own sound)
    "/Game/BeatBreaker/Maps/L_E_Backstage": [("None", "kane_defeated", "Area_LightlessDawn", VOL),
                                             ("kane_defeated", "eve_s1", "Area_DreamsBecomeReal", VOL)],
}
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()

# ---- 1) import
tasks = []
for n in TRACKS:
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", os.path.join(unreal.Paths.project_dir(), "Tools", "Music_wav", "Area", n + ".wav"))
    t.set_editor_property("destination_path", MUSIC)
    t.set_editor_property("destination_name", "SW_" + n)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    tasks.append(t)
at.import_asset_tasks(tasks)

# ---- 2) sound class + mix
SC = AUDIO + "/SC_BB_Music"
sc = unreal.load_asset(SC) if eal.does_asset_exist(SC) else at.create_asset("SC_BB_Music", AUDIO, unreal.SoundClass, unreal.SoundClassFactory())
eal.save_loaded_asset(sc)
MIX = AUDIO + "/MIX_BB_Dialogue"
mix = unreal.load_asset(MIX) if eal.does_asset_exist(MIX) else at.create_asset("MIX_BB_Dialogue", AUDIO, unreal.SoundMix, unreal.SoundMixFactory())
adj = unreal.SoundClassAdjuster()
adj.set_editor_property("sound_class_object", sc)
adj.set_editor_property("volume_adjuster", DUCK)
adj.set_editor_property("pitch_adjuster", 1.0)
adj.set_editor_property("apply_to_children", True)
mix.set_editor_property("sound_class_effects", [adj])
mix.set_editor_property("fade_in_time", 0.6)
mix.set_editor_property("fade_out_time", 1.2)
mix.set_editor_property("duration", -1.0)
eal.save_loaded_asset(mix)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
waves = [str(d.package_name) for d in ar.get_assets_by_path(MUSIC, True) if str(d.asset_class_path.asset_name) == "SoundWave"]
for p in waves:
    w = unreal.load_asset(p)
    w.set_editor_property("sound_class_object", sc)
    if p.split("/")[-1].startswith("SW_Area_"):
        w.set_editor_property("looping", True)
    eal.save_loaded_asset(w)
    print("music wave", p.split("/")[-1], "%.1fs" % w.get_editor_property("duration"), "loop", w.get_editor_property("looping"))

# ---- 3) one AreaMusic actor per level
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for lvl, table in LEVELS.items():
    les.load_level(lvl)
    mapname = lvl.split("/")[-1]
    # only this map's own actor (the lobby / backstage stream the hall in, which has its own AreaMusic)
    les.set_current_level_by_name(mapname)
    act = None
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "AreaMusic" and a.get_outer().get_outer().get_name() == mapname:
            act = a
    if act is None:
        act = eas.spawn_actor_from_class(unreal.BBAreaMusic, unreal.Vector(0, 0, 300), unreal.Rotator(0, 0, 0))
        act.set_actor_label("AreaMusic")
        act.set_folder_path("Story")
    entries = []
    for start, stop, track, vol in table:
        e = unreal.BBAreaMusicEntry()
        e.set_editor_property("start_flag", start)
        e.set_editor_property("stop_flag", stop)
        e.set_editor_property("music", unreal.load_asset(MUSIC + "/SW_" + track))
        e.set_editor_property("volume", vol)
        entries.append(e)
    act.set_editor_property("entries", entries)
    les.save_current_level()
    print("level", lvl.split("/")[-1], [(str(e.get_editor_property("start_flag")), str(e.get_editor_property("stop_flag")), e.get_editor_property("music").get_name()) for e in act.get_editor_property("entries")])
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
print("done")
