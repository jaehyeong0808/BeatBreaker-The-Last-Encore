# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
counts = {}
for a in eas.get_all_level_actors():
    f = str(a.get_folder_path()).split("/")
    k = "/".join(f[:2]) if len(f) > 1 else f[0]
    counts[k] = counts.get(k, 0) + 1
print("A actors:", sum(counts.values()), sorted(counts.items()))
names = [a.get_actor_label() for a in eas.get_all_level_actors()]
for n in ("Poster_ECHO", "Entrance_Door", "Marquee_ECHO_Sign", "Blocker_Left", "Blocker_Front", "Moonlight", "PP_Night"):
    print(" ", n, n in names)
ps = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]
print("player start:", [p.get_actor_location() for p in ps])
# [AI] 끝
