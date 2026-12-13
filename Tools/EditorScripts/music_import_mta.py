import unreal, os
# Imports Tools\Music_wav\MTA.wav (Kevin MacLeod, CC BY 4.0) -> /Game/BeatBreaker/Audio/Music/SW_MTA (tutorial / practice robot).
at = unreal.AssetToolsHelpers.get_asset_tools()
t = unreal.AssetImportTask()
t.set_editor_property("filename", os.path.join(unreal.Paths.project_dir(), "Tools", "Music_wav", "MTA.wav"))
t.set_editor_property("destination_path", "/Game/BeatBreaker/Audio/Music")
t.set_editor_property("destination_name", "SW_MTA")
t.set_editor_property("replace_existing", True)
t.set_editor_property("automated", True)
t.set_editor_property("save", True)
at.import_asset_tasks([t])
s = unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_MTA")
print("MTA imported", s, s.get_editor_property("duration") if s else None)
