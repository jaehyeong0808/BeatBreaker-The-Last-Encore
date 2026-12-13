import unreal
# 2026-12-06 (29장): no music in the lobby. The LAST ENCORE loop is now the title music (heard from outside the closed
# venue); playing it again inside the dead, powerless lobby repeated it and took away the silence that makes the
# abandoned venue feel abandoned. Removes Act_LobbyBGM (created by music_lastencore_apply.py, 27장). The flag
# "lobby_entered" stays (harmless). Re-runnable.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
gone = 0
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "Act_LobbyBGM":
        eas.destroy_actor(a)
        gone += 1
print("removed Act_LobbyBGM:", gone, "saved", les.save_current_level())
