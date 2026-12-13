# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_PrologueMessageTest")
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
print("lot actors", len([k for k in acts if k.startswith("Lot_")]))
for k in ("Poster_KainHiatus", "Cam_Poster_KainHiatus", "Spot_Poster_KainHiatus", "Spot_KioskFront", "Poster_HallClosed"):
    print(k, acts[k].get_actor_location() if k in acts else "MISSING")
# [AI] 끝
