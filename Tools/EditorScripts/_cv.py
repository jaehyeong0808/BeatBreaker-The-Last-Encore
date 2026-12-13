import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for c in 'r.Shadow.Virtual.Cache 1'.split(';'):
    unreal.SystemLibrary.execute_console_command(w, c)
print('cvar', 'r.Shadow.Virtual.Cache 1')