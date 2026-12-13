# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, os
# 2026-12-06: imports the real punch hits (Tools\Sfx\Punch, made by sfx_punch_make with Blender) to
# /Game/BeatBreaker/Audio/Sfx/SW_BB_PunchH_0..4 / SW_BB_PunchL_0..4, and the finale song Exhilarate
# (Tools\Music_wav\Exhilarate.wav) to /Game/BeatBreaker/Audio/Music/SW_Exhilarate.
root = unreal.Paths.project_dir()
jobs = []
for kind in ("H", "L"):
    for i in range(5):
        name = "SW_BB_Punch%s_%d" % (kind, i)
        jobs.append((os.path.join(root, "Tools", "Sfx", "Punch", name + ".wav"), "/Game/BeatBreaker/Audio/Sfx", name))
jobs.append((os.path.join(root, "Tools", "Music_wav", "Exhilarate.wav"), "/Game/BeatBreaker/Audio/Music", "SW_Exhilarate"))
tasks = []
for path, dest, name in jobs:
    if not os.path.exists(path):
        print("MISSING", path)
        continue
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", path)
    t.set_editor_property("destination_path", dest)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for t in tasks:
    for p in t.get_editor_property("imported_object_paths"):
        a = unreal.load_asset(p)
        print("imported", p, "%.2fs" % a.get_editor_property("duration"))
# [AI] 끝
