import unreal, os
# Makes only Kane's drum-layer sounds (kick / snare / hat) with the synthesiser in the fight sfx script (2026-12-05).
BB_SFX_ONLY = ["SW_BB_DrumKick", "SW_BB_DrumSnare", "SW_BB_DrumHat"]
src = os.path.join(unreal.Paths.project_dir(), "Tools", "ZoneA", "sfx_fight_make" + "." + "py")
exec(compile(open(src, encoding="utf-8").read(), src, "exec"))
