import unreal
# (2026-12-13, handover 63) After the C++ build: hit reactions (hitreact_bake_1213) on the three fights with Kane / Eve.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
A = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
H = "/Game/BeatBreaker/Characters/Anims/Fight/HitReact/"
LIGHT = [unreal.load_asset(H + n) for n in ("BB_HR_Light_A", "BB_HR_Light_B", "BB_HR_Light_C", "BB_HR_Med", "BB_HR_Head")]
HEAVY = unreal.load_asset(H + "BB_HR_Heavy")
for n in ("Fight_Kane", "Fight_Eve", "Fight_Final"):
    f = A[n]
    f.set_editor_property("opponent_hit_reacts", LIGHT)
    f.set_editor_property("opponent_hit_heavy", HEAVY)
    f.set_editor_property("opponent_hit_react_rate", 1.15)
    print(n, len(f.get_editor_property("opponent_hit_reacts")), f.get_editor_property("opponent_hit_heavy").get_name())
les.save_current_level()
