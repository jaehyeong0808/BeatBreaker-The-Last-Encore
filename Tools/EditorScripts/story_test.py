# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
# Story play test helper (run during PIE). Steps separated by ';' e.g.
#   "flags:hall_entered,records_heard;tp:9680,-1052,200,0;state"
# tp:x,y,z,yaw | f (press F) | skip (Tab) | flags:a,b | clear:a | state | actors | shot:name (UI screenshot) | cmd:<console>
import unreal
STEPS = "__STEP__"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn() if pc else None

def by_label(prefixes):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        lab = a.get_actor_label() if hasattr(a, "get_actor_label") else a.get_name()
        if any(lab.startswith(p) for p in prefixes):
            out.append((lab, a))
    return sorted(out, key=lambda t: t[0])

for step in [s.strip() for s in STEPS.split(";") if s.strip()]:
    if step.startswith("tp:"):
        x, y, z, yaw = [float(v) for v in step[3:].split(",")]
        pawn.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False, True)
        pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-5.0, yaw=yaw))
        print("tp ->", step[3:])
    elif step == "f":
        story.press_interact(); print("F pressed")
    elif step == "skip":
        story.press_skip(); print("Tab pressed")
    elif step.startswith("choose:"):
        print("choosing:", story.is_choosing()); story.choose_option(int(step[7:])); print("option", step[7:])
    elif step.startswith("flags:"):
        for f in step[6:].split(","):
            story.set_flag(f)
        print("flags set", step[6:])
    elif step.startswith("obj:"):
        story.set_objective(step[4:]); print("objective set")
    elif step.startswith("shot:"):
        unreal.SystemLibrary.execute_console_command(w, "shot showui")
        print("ui shot requested", step[5:])
    elif step.startswith("cmd:"):
        unreal.SystemLibrary.execute_console_command(w, step[4:]); print("cmd", step[4:])
    elif step == "state":
        l = pawn.get_actor_location()
        print("pos (%.0f, %.0f, %.0f)" % (l.x, l.y, l.z))
        print("flags:", sorted(str(f) for f in story.get_flags()))
        print("objective:", story.get_objective())
        print("playing:", story.is_playing_lines(), "| line:", story.get_current_line_text().replace("\n", " / ")[:90])
        print("prompt:", story.get_current_prompt(), "| choosing:", story.is_choosing())
    elif step == "actors":
        for lab, a in by_label(["Kane_StandIn", "Eve_StandIn", "Gate_", "LiveLink_ScreenCover", "StageScreen_Cover"]):
            l = a.get_actor_location()
            extra = ""
            if lab.startswith("Gate_"):
                extra = " open=%s" % a.is_open()
            print("%-22s hidden=%s (%.0f, %.0f, %.0f)%s" % (lab, a.is_hidden_ed() if False else a.get_editor_property("hidden"), l.x, l.y, l.z, extra))
        for lab, a in by_label(["StageWash_", "HallGuide_6200_L", "EveWorkLight", "RionSpot_Blue"]):
            lc = a.get_component_by_class(unreal.LightComponent)
            print("%-34s I=%.1f" % (lab, lc.get_editor_property("intensity")))
        acs = [c for c in unreal.ObjectIterator(unreal.AudioComponent) if c.get_world() == w and c.is_playing()]
        print("audio playing:", [c.get_editor_property("sound").get_name() for c in acs if c.get_editor_property("sound")])
    elif step == "fight" or step.startswith("fight:"):
        # fight            -> state of every beat fight
        # fight:Label:act  -> act = skip (intro) | win | attack | dodge | q | e | r | start
        parts = step.split(":")
        for lab, a in by_label(["Fight_"]):
            if len(parts) == 3 and parts[1] == lab:
                act = parts[2]
                if act == "skip": a.skip_intro()
                elif act == "win": a.force_win()
                elif act == "attack": a.press_attack()
                elif act == "dodge": a.press_dodge()
                elif act == "start": a.start_fight()
                elif act in ("q", "e", "r"): a.press_skill("qer".index(act))
                print("fight", lab, act)
            print("%-12s %-6s section %d  leon %.0f  opp %.0f" % (lab, a.get_state_name(), a.get_section_index(), a.get_player_health(), a.get_opponent_health_value()))
    else:
        print("unknown step", step)
# [AI] 끝
