# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE: play an anim on Leon's mesh (single node) and report the arm bone angle, for T-pose hunting.
ANIM = "/Game/BeatBreaker/Characters/Anims/Fight/H2H_PunchCombo03_Mixamo.H2H_PunchCombo03_Mixamo"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
m = pawn.mesh
a = unreal.load_asset(ANIM)
m.play_animation(a, True)
print("PLAY", a.get_name(), "mode", m.get_animation_mode(), "anim inst", m.get_anim_instance())
# [AI] 끝
