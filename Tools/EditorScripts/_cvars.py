import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for v in ("r.MegaLights.EnableForProject", "r.MegaLights", "r.RayTracing", "r.RayTracing.Shadows", "r.Nanite.AllowMaskedMaterials", "r.Shadow.Virtual.Enable", "r.Lumen.HardwareRayTracing"):
    try:
        print(v, unreal.SystemLibrary.get_console_variable_int_value(v))
    except Exception as e:
        print(v, "?", e)