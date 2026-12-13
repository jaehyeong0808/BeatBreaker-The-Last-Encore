import unreal, os
# 2026-12-05: Eve's rehearsal song EDM Detection Mode -> "Shiny Tech" (Kevin MacLeod, incompetech.com, CC BY 4.0).
# User picked it from 5 candidates (bright techno-pop, "fashion show runway"; beat clearest on small speakers).
# Measured (beat_phase / beat_sections scripts on Tools\Music_wav\ShinyTech.wav): 138.00 BPM, first beat 0.039 s
# (kick fold 0.022 s + the method's 0.017 s offset measured on EDM Detection Mode), downbeat = first beat,
# 8-bar phrases: loud 8-39, breakdown 40-55, loud 56-79 (72-79 loudest), breakdown 80-95, build 96-103, loud 104-119.
# Sections = 24-bar loops (96 beats, same count as before):
#   1  bars  8-32  (music starts at bar 6, so the intro shots + count land on the phrase start)
#   2  bars 56-80  (climax at the end of the loop)
#   3  bars 96-120 (build -> last loud phrase)
# EDM Detection Mode stays for LAST ENCORE (lobby, phone, final performance, credits).
BPM = 138.0
FIRST = 0.039
BAR = 4 * 60.0 / BPM


def bar(n):
    return round(FIRST + n * BAR, 3)


at = unreal.AssetToolsHelpers.get_asset_tools()
t = unreal.AssetImportTask()
t.set_editor_property("filename", os.path.join(unreal.Paths.project_dir(), "Tools", "Music_wav", "ShinyTech.wav"))
t.set_editor_property("destination_path", "/Game/BeatBreaker/Audio/Music")
t.set_editor_property("destination_name", "SW_ShinyTech")
t.set_editor_property("replace_existing", True)
t.set_editor_property("automated", True)
t.set_editor_property("save", True)
at.import_asset_tasks([t])
song = unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_ShinyTech")
print("SHINY imported", song.get_editor_property("duration"))

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
fe = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Fight_Eve"][0]
LOOPS = [(6, 8, 32), (56, 56, 80), (96, 96, 120)]
secs = list(fe.get_editor_property("sections"))
for i, (st, ls, le) in enumerate(LOOPS):
    s = secs[i]   # struct copy: modified, then written back by index below
    s.set_editor_property("music", song)
    s.set_editor_property("bpm", BPM)
    s.set_editor_property("first_beat", FIRST)
    s.set_editor_property("music_start", bar(st))
    s.set_editor_property("loop_start", bar(ls))
    s.set_editor_property("loop_end", bar(le))
    secs[i] = s
fe.modify()
fe.set_editor_property("sections", secs)
les.save_all_dirty_levels()
for s in fe.get_editor_property("sections"):
    print("SEC", s.get_editor_property("label"), s.get_editor_property("bpm"), s.get_editor_property("first_beat"),
          s.get_editor_property("music_start"), s.get_editor_property("loop_start"), s.get_editor_property("loop_end"),
          s.get_editor_property("music").get_name())
