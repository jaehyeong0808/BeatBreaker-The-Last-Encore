import unreal
# Deletes editor actors whose label starts with TMP_.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = 0
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("TMP_"):
        eas.destroy_actor(a)
        n += 1
print("deleted", n)
