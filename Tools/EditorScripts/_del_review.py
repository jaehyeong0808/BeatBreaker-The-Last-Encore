import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n=0
for a in eas.get_all_level_actors():
    if str(a.get_folder_path())=='Review':
        eas.destroy_actor(a); n+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_all_dirty_levels()
print('review removed', n)
