# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
FOLDER = "/Game/AbandonedPowerPlant/Assets/Doors"
for p in unreal.EditorAssetLibrary.list_assets(FOLDER, recursive=True):
    print(p)
# [AI] 끝
