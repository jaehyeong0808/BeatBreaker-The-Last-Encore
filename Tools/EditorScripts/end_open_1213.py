import unreal, math
# (2026-12-13, handover 64) The ending = OUR stage for the first 18 s, then the teammates' video from "얼마 후" (user: the dialogue
# right after the 2-on-1 must continue on the current stage; the newspaper and everything after it stay the teammates' video).
# Order, cut times, camera positions/moves, the three's places and the fight beats are copied from the teammates' ending pack
# (read, not run): Restore3D/ending3D (shot() + finale()), moves (trio()), endingEdit (edit()) (subtitle and fade times):
#   0.00-1.86  wide from audience-left, trucking right   — the last exchange: Kane's kick (Leon dodges back), Leon's strike
#   1.86-6.92  high wide from far left, slow push        —   (Kane reels), Kane's strike, slow motion + flash on 3.5 s, then the
#                                                          three stop and stand; Leon turns to Kane (6.3 s)
#   6.92-9.88  Kane medium close-up from Leon's place     — 케인 "이제야 끝났네." 7.35-9.76 (Leon hidden, as in the pack)
#   9.88-14.7  Leon medium close-up from Kane's place     — Leon looks round the stage, 리온 "아니. 다시 시작할 수 있겠지." 11.64-14.67,
#                                                          a small nod (Kane hidden)
#   14.7-18.0  wide of the three, pulling back            — fade to black 16-18 s
#   17.95-     MS_Ending from 17.95 s ("얼마 후", newspaper, tidying, poster, credits) — the video's own sound carries on.
# Their coordinates (m, x = right, y = towards the back wall, stage floor z 0.91) -> ours: X = 10990 + (y-7.64)*100,
# Y = (x+0.76)*100, Z = 117 + (z-0.91)*100 (Leon's mark = the stage centre the 2-on-1 is fought on). Their f = vertical FOV.
# Music: Exhilarate from 133.13 s (the video's sound starts there), fading out with the picture 16-18 s.
# Re-runnable (END2_* rebuilt). Back to the whole video: Tools/ZoneA/ch63_record_mode (MODE = "video").
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
FOLDER = "Story/Ending1213_Open"
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith("END2_"):
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
S = unreal.BBLineStyle


def V(x, y, z): return unreal.Vector(x, y, z)


def ld(p):
    a = unreal.load_asset(p)
    if a is None:
        raise RuntimeError("missing " + p)
    return a


def W(x, y, z=None):
    """the pack's metres -> our stage"""
    p = (10990.0 + (y - 7.64) * 100.0, (x + 0.76) * 100.0)
    return p if z is None else (p[0], p[1], 117.0 + (z - 0.91) * 100.0)


def hfov(vfov):
    return math.degrees(2.0 * math.atan(math.tan(math.radians(vfov) / 2.0) * 16.0 / 9.0))


def cam(label, eye, target, vfov):
    pos, look = W(*eye), W(*target)
    rot = unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*look))
    c = eas.spawn_actor_from_class(unreal.CameraActor, V(*pos), rot)
    c.set_actor_label("END2_Cam_" + label)
    c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", hfov(vfov))
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c


def mark(label, x, y):
    X, Y = W(x, y)
    a = eas.spawn_actor_from_class(unreal.TargetPoint, V(X, Y, 117.0), unreal.Rotator())
    a.set_actor_label("END2_M_" + label)
    a.set_folder_path(FOLDER)
    return a


def line(speaker, text, shot, dur, cues=(), blend=0.0, nosub=False):
    l = unreal.BBLine()
    l.set_editor_property("speaker", speaker)
    l.set_editor_property("text", text)
    l.set_editor_property("style", S.PRESENT)
    l.set_editor_property("duration", dur)
    l.set_editor_property("shot", shot)
    l.set_editor_property("shot_blend", blend)
    l.set_editor_property("hide_player", True)
    l.set_editor_property("cues", list(cues))
    l.set_editor_property("cinematic", True)
    l.set_editor_property("no_subtitle", nosub)
    return l


def cue(actor=None, delay=0.0, move=None, a=None, start=0.0, end=0.0, loop=False, face=None, turn=0.35, show=None, hide=None,
        rate=1.0, flag=None, snd=None, vol=1.0):
    c = unreal.BBCue()
    if flag:
        c.set_editor_property("set_flag", flag)
    c.set_editor_property("actor", actor)
    c.set_editor_property("delay", delay)
    c.set_editor_property("move_to", move)
    c.set_editor_property("snap_to_floor", True)
    c.set_editor_property("anim", a)
    c.set_editor_property("anim_start", start)
    c.set_editor_property("anim_end", end)
    c.set_editor_property("loop", loop)
    c.set_editor_property("play_rate", rate)
    c.set_editor_property("face_target", face)
    c.set_editor_property("turn_time", turn)
    c.set_editor_property("show", show)
    c.set_editor_property("hide", hide)
    if snd:
        c.set_editor_property("sound", snd)
        c.set_editor_property("sound_volume", vol)
    return c


# ---------------- cast and clips ----------------
LEON, KANE, EVE = A["Leon_CS04"], A["Kane_StandIn"], A["Eve_StandIn"]
fight = A["Fight_Final"]
AN = "/Game/BeatBreaker/Characters/Anims/"
CL = AN + "Story/CS07/Clear/"
STANCE = ld(AN + "Fight/H2H_Idle_Mixamo")
KICK = ld(AN + "Mma_Kick")                       # trio turn 1: Kane, Mma_Kick (hit .48)
ATK1 = ld(AN + "Fight/MM_Attack_01_Mixamo")      # turn 2: Leon, MM_Attack_01 (.5); turn 3: Kane, MM_Attack_01 (.5)
DODGE = fight.get_editor_property("player_dodge_back")
REEL = ld(AN + "Fight/HitReact/BB_HR_Med")
IDLE_L, IDLE_K, IDLE_E = ld(CL + "MM_Idle_Mixamo_L"), ld(CL + "MM_Idle_Mixamo_K"), ld(CL + "MM_Idle_Mixamo_E")
LOOKAROUND = ld(AN + "Story/CS07/MX_L_LookingAround")
NOD = ld(CL + "MX_L_HardNod_L")
RELIEVED = ld(CL + "MX_E_Relieved_E")
# (no cue sounds: with the hit/dodge cue sounds in this scene the video after it stalled on its first frame - tests 13:16-13:40;
#  without them it plays every time. The scene has the music under it, as the pack has.)
STICKS = [A["KaneStick_R"], A["KaneStick_L"]]

# the three (pack: Leon (-.76,7.64); Eve and Kane 1.7 m from him at +-0.73 rad, at rest (.48,8.79) / (.56,6.55))
mL, mE, mK = mark("Leon", -0.76, 7.64), mark("Eve", 0.48, 8.79), mark("Kane", 0.56, 6.55)

# ---------------- cameras (pack shot()) ----------------
C1a = cam("Open_A", (-2.74, 4.2, 2.62), (0.02, 7.55, 1.96), 37)                 # t 0
C1b = cam("Open_B", (-2.74 + 0.44 * 1.86, 4.2, 2.62), (0.02, 7.55, 1.96), 37)   # t 1.86
C2a = cam("High_A", (-4.45 + 0.33 * -0.14, 1.2 + 0.47 * -0.14, 3.34), (0.0, 7.7, 2.17), 36)
C2b = cam("High_B", (-4.45 + 0.33 * 4.92, 1.2 + 0.47 * 4.92, 3.34), (0.0, 7.7, 2.17), 36)
C3 = cam("Kane", (-0.87 + 0.11 * 1.4, 7.56, 2.48), (0.56, 6.55, 2.365), 28)     # mid-shot position of the small drift
C4 = cam("Leon", (0.97 - 0.054 * 2.3, 6.81 - 0.044 * 2.3, 2.46), (-0.76, 7.59, 2.36), 28)
C5a = cam("Three_A", (-2.68, 1.85, 2.92), (0.0, 7.63, 2.36), 36)
C5b = cam("Three_B", (-2.68, 1.85 - 0.82 * 3.3, 2.92), (0.0, 7.63, 2.36), 36)

# ---------------- light flash on the last blow (pack: fire .65*exp(-5|t-3.5|)) ----------------
fl = eas.spawn_actor_from_class(unreal.PointLight, V(*W(-0.1, 7.1, 2.3)), unreal.Rotator())
fl.set_actor_label("END2_Flash")
fl.set_folder_path(FOLDER)
lc = fl.get_component_by_class(unreal.LightComponent)
lc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
lc.set_intensity(55.0)   # 450 cd blew the picture out, 80 still glared (tests)
lc.set_light_color(unreal.LinearColor(1.0, 0.82, 0.7, 1.0))
lc.set_attenuation_radius(900.0)
lc.set_cast_shadows(False)
fl.set_actor_hidden_in_game(True)

# ---------------- fade to black 16-18 s ----------------
fade = eas.spawn_actor_from_class(unreal.BBFlagAction, V(10990.0, 0.0, 1520.0), unreal.Rotator())
fade.set_actor_label("END2_Act_FadeOut")
fade.set_folder_path(FOLDER)
fade.set_editor_property("trigger_flag", "end_open_fade")
fade.set_editor_property("screen_fade", unreal.BBScreenFade.TO_BLACK)
fade.set_editor_property("fade_time", 2.0)
fade.set_editor_property("lock_player", False)
# the camera fade is drawn over the HUD's movie too (first test: the video ran unseen behind black) -> clear it as the video
# line starts; the video's own first frames there are black ("얼마 후" fades in at 18 s)
unfade = eas.spawn_actor_from_class(unreal.BBFlagAction, V(10990.0, 0.0, 1560.0), unreal.Rotator())
unfade.set_actor_label("END2_Act_FadeClear")
unfade.set_folder_path(FOLDER)
unfade.set_editor_property("trigger_flag", "end_open_movie")
unfade.set_editor_property("screen_fade", unreal.BBScreenFade.FROM_BLACK)
unfade.set_editor_property("fade_time", 0.01)
unfade.set_editor_property("lock_player", False)


def attack(actor, anim, t0, hit, turn=240.0 / 170.0, slow_after=None):
    """one trio turn (2 beats at 170 BPM): the clip reaches its hit frame at mid-turn, then plays out (as moves.trio)"""
    L = anim.get_play_length()
    half = turn / 2.0
    out = [cue(actor, delay=max(t0, 0.0), a=anim, rate=hit * L / half)]
    if slow_after:
        out.append(cue(actor, delay=t0 + half, a=anim, start=hit * L, rate=(1.0 - hit) * L / slow_after))
    else:
        out.append(cue(actor, delay=t0 + half, a=anim, start=hit * L, rate=(1.0 - hit) * L / half))
        out.append(cue(actor, delay=t0 + turn, a=STANCE, loop=True))
    return out


T = 240.0 / 170.0
FIGHT = (
    [cue(LEON, show=LEON), cue(LEON, move=mL, a=STANCE, loop=True), cue(KANE, move=mK, a=STANCE, loop=True), cue(EVE, move=mE, a=STANCE, loop=True)]
    + [cue(KANE, show=KANE), cue(EVE, show=EVE)] + [cue(s, hide=s) for s in STICKS]
    + [cue(LEON, face=KANE, turn=0.01), cue(KANE, face=LEON, turn=0.01), cue(EVE, face=LEON, turn=0.01)]
    # turn 1 (t -0.03): Kane's kick — Leon slips back from it
    + attack(KANE, KICK, -0.03, 0.48)
    + [cue(LEON, delay=0.5, a=DODGE, rate=1.25), cue(LEON, delay=1.25, a=STANCE, loop=True)]
    # turn 2 (t 1.38): Leon strikes Kane — Kane reels
    + attack(LEON, ATK1, 1.383, 0.5)
    + [cue(KANE, delay=2.06, a=REEL, rate=1.15), cue(KANE, delay=2.75, a=STANCE, loop=True)]
    # turn 3 (t 2.80): Kane's strike; on 3.5 s the flash and slow motion to 4.45 s, Leon slips it
    + attack(KANE, ATK1, 2.795, 0.5, slow_after=0.95)
    + [cue(LEON, delay=3.38, a=DODGE, rate=0.8), cue(fl, delay=3.45, show=fl), cue(fl, delay=3.72, hide=fl)]
    # 4.45 s: the three stop and stand, breathing; Leon turns to Kane (6.28-6.92)
    + [cue(LEON, delay=4.45, a=IDLE_L, loop=True), cue(KANE, delay=4.5, a=IDLE_K, loop=True), cue(EVE, delay=4.4, a=IDLE_E, loop=True),
       cue(KANE, delay=4.5, face=LEON, turn=0.8), cue(EVE, delay=4.45, face=LEON, turn=0.9), cue(LEON, delay=6.28, face=KANE, turn=0.64)]
)
# light for the faces (B of end_light_compare, from end_place_1213) if it is in the map
KEYL = A.get("END_KeyLight")
if KEYL:
    FIGHT += [cue(KEYL, show=KEYL), cue(KEYL, delay=17.9, hide=KEYL)]

OPEN = [
    line("", "(마지막 공방)", C1a, 0.05, FIGHT, nosub=True),
    line("", "", C1b, 1.81, blend=1.81, nosub=True),
    line("", "", C2a, 0.05, nosub=True),
    line("", "(세 사람이 동시에 멈춘다)", C2b, 5.01, blend=5.01, nosub=True),
    # Kane close-up (Leon hidden, as in the pack)
    line("", "", C3, 0.43, [cue(LEON, hide=LEON)], nosub=True),
    line("케인", "이제야 끝났네.", C3, 2.41),
    line("", "", C3, 0.12, nosub=True),
    # Leon close-up (Kane hidden): he looks round the stage, then answers
    # (first test: the LookingAround / HardNod clips turned his head right away from the lens - the pack only turns it a little)
    line("", "", C4, 1.76, [cue(LEON, show=LEON), cue(KANE, hide=KANE), cue(LEON, face=KANE, turn=0.01), cue(LEON, a=IDLE_L, loop=True),
                            cue(LEON, delay=0.3, face=C4, turn=1.3)], nosub=True),
    line("리온", "아니. 다시 시작할 수 있겠지.", C4, 3.03, [cue(LEON, delay=1.6, face=KANE, turn=1.0)]),
    # wide of the three, pulling back; fade out with the music
    line("", "", C5a, 0.05, [cue(KANE, show=KANE), cue(EVE, delay=0.2, a=RELIEVED, end=3.0), cue(None, delay=1.28, flag="end_open_fade"),
                             cue(None, delay=1.28, flag="end_open_music_out")], nosub=True),
    line("", "(세 사람이 서로를 바라본다)", C5b, 3.23, blend=3.23, nosub=True),
]
t_open = sum(l.get_editor_property("duration") for l in OPEN)

mv = unreal.BBLine()
MOVIE_AT = 17.95
mv.set_editor_property("text", "[엔딩 영상] 얼마 후 · 신문 · 정리하는 세 사람 · 새 포스터 · 크레딧")
mv.set_editor_property("style", S.SYSTEM)
mv.set_editor_property("duration", 65.0 - MOVIE_AT + 1.0)
mv.set_editor_property("no_subtitle", True)
mv.set_editor_property("cinematic", True)
mv.set_editor_property("movie", ld("/Game/BeatBreaker/Movies/MS_Ending"))
mv.set_editor_property("movie_start", MOVIE_AT)
mv.set_editor_property("cues", [cue(None, flag="end_open_movie")])

fe = A["Act_FinalEnd"]
fe.set_editor_property("lines", OPEN + [mv])
fe.set_editor_property("music", ld("/Game/BeatBreaker/Audio/Music/SW_Exhilarate"))
fe.set_editor_property("music_volume", 0.5)
fe.set_editor_property("music_start_time", 133.13)
fe.set_editor_property("music_bpm", 0.0)
fe.set_editor_property("music_stop_flag", "end_open_music_out")
fe.set_editor_property("screen_fade", unreal.BBScreenFade.FROM_BLACK)   # pack: fade in 0-0.38 s
fe.set_editor_property("fade_time", 0.38)
fe.set_editor_property("lights_on", [A["StageWash_Red"], A["StageWash_Violet"], A["StageWash_Blue"]])
fe.set_editor_property("lights_off", [])
fe.set_editor_property("light_fade_time", 1.2)
les.save_current_level()
print("ending open (engine %.2f s) + MS_Ending from %.2f s; dodge %s" % (t_open, MOVIE_AT, DODGE.get_name() if DODGE else None))
