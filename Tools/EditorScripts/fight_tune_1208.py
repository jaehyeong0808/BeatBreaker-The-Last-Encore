import unreal
# 2026-12-08 (user feedback):
#  - Finisher: the old RoundhouseKick clip is a low leg sweep that reads as "kicking both legs sideways".
#    H2H_Kick04 = low kick (0.6 s) then a clear high kick peaking at 1.3-1.4 s -> hit at 1.35 s. All 4 fights.
#  - LAST ENCORE (Fight_Final) longer: music from bar 32 (the quiet dip, during the intro shots and count), fight from
#    bar 34, the build-up rises into the loud part at bar 40 and runs to the final hit at bar 96 -> about 88 s (was 62 s).
#  - Eve restore (Fight_Eve) longer: goals 100/120/150 -> 140/170/210 (each 24-bar loop plays further / repeats).
# Run with L_E_Backstage loaded. Re-runnable.
_ft_eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
_ft_les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
_ft_acts = {a.get_actor_label(): a for a in _ft_eas.get_all_level_actors()}
_ft_kick = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Fight/H2H_Kick04_Mixamo")
if not _ft_kick:
    raise RuntimeError("H2H_Kick04_Mixamo missing")
for _n in ("Fight_Kane", "Fight_Eve", "Fight_Rehearsal", "Fight_Final"):
    _f = _ft_acts.get(_n)
    if not _f:
        print("skip", _n)
        continue
    _f.modify()
    _f.set_editor_property("player_finisher", _ft_kick)
    _f.set_editor_property("player_finisher_hit", 1.35)
    print(_n, "finisher", _f.get_editor_property("player_finisher").get_name(), _f.get_editor_property("player_finisher_hit"))

_FT_FIRST = 1.101
_FT_BAR = 4 * 60.0 / 170.0


def _ft_bar(n):
    return round(_FT_FIRST + n * _FT_BAR, 3)


_ff = _ft_acts["Fight_Final"]
_secs = list(_ff.get_editor_property("sections"))
_s = _secs[0]
_s.set_editor_property("music_start", _ft_bar(32))
_s.set_editor_property("loop_start", _ft_bar(34))
_s.set_editor_property("loop_end", _ft_bar(96))
_secs[0] = _s
_ff.set_editor_property("sections", _secs)

_fe = _ft_acts["Fight_Eve"]
_secs = list(_fe.get_editor_property("sections"))
for _i, _g in enumerate((140.0, 170.0, 210.0)):
    if _i < len(_secs):
        _s = _secs[_i]
        _s.set_editor_property("goal", _g)
        _secs[_i] = _s
_fe.modify()
_fe.set_editor_property("sections", _secs)

for _n in ("Fight_Final", "Fight_Eve"):
    for _s in _ft_acts[_n].get_editor_property("sections"):
        print(_n, _s.get_editor_property("label"), "music %.3f loop %.3f-%.3f goal %.0f" % (
            _s.get_editor_property("music_start"), _s.get_editor_property("loop_start"),
            _s.get_editor_property("loop_end"), _s.get_editor_property("goal")))
