# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# (2026-12-13) Kane's count-in click: one real drumstick hit cut from Big Sound Bank "Drumsticks #4" (id 1970, Joseph SARDIN, CC0).
# Source WAV kept in Tools/Sfx/CC0_BigSoundBank_1970_Drumsticks4.wav, the cut in Tools/Sfx/SW_BB_StickCount.wav.
import unreal

t = unreal.AssetImportTask()
t.set_editor_property("filename", r"C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\Sfx\SW_BB_StickCount.wav")
t.set_editor_property("destination_path", "/Game/BeatBreaker/Audio/Sfx")
t.set_editor_property("destination_name", "SW_BB_StickCount")
t.set_editor_property("replace_existing", True)
t.set_editor_property("automated", True)
t.set_editor_property("save", True)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
a = unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_StickCount")
print("STICK", a, a.get_editor_property("duration") if a else None)
# [AI] 끝
