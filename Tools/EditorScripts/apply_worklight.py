# 12-04: backstage spine worklight -> 40% + warm (choice D)
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "BBL_Backstage_worklight_spill":
        c = a.get_component_by_class(unreal.LightComponent)
        a.modify(); c.modify()
        old = c.get_editor_property("intensity")
        c.set_editor_property("intensity", 5.96)
        c.set_editor_property("light_color", unreal.Color(r=255, g=170, b=100, a=255))
        print("worklight", old, "->", c.get_editor_property("intensity"), "level:", a.get_level().get_path_name())
ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_all_dirty_levels()
print("saved dirty levels:", ok)
