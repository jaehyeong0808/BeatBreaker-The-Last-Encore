# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
m = unreal.load_asset("/Game/BeatBreaker/Posters/Entrance/MI_Poster_KainHiatus")
unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(m, "Glow", 0.35)
unreal.EditorAssetLibrary.save_loaded_asset(m, False)
print("ok")
# [AI] 끝
