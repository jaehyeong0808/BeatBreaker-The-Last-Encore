# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
# PIE: plays each anim in ANIMS on Leon for its length and records the lowest foot/toe height above the floor
# (capsule bottom) - shows anims that hover (> ~3 cm) or sink. CMD start | stat
CMD = "__CMD__"
ANIMS = [
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_CombatIdle",
    "/Game/BeatBreaker/Characters/Anims/Fight/H2H_Idle_Mixamo",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Attack1_Jab",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Attack2_Cross",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Attack3_Hook",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Attack4_RoundhouseKick",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Skill_Kick",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Skill_UppercutJab",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Counter_BackFlipUppercut",
    "/Game/BeatBreaker/Characters/Anims/Mma_Kick",
    "/Game/BeatBreaker/Characters/Anims/Fight/H2H_Kick02_Mixamo",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Walk_Fwd",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Strafe_Left",
    "/Game/BeatBreaker/Characters/Anims/Retargeted/MF_Unarmed_Walk_Fwd_Mixamo",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_Dodge_Forward",
    "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_HitReact_Head",
]
BONES = ["LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase", "LeftToe_End", "RightToe_End"]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
B = getattr(builtins, "_bb_foot", None)
if CMD == "start":
    if B and B.get("h"):
        unreal.unregister_slate_post_tick_callback(B["h"])
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
    cap = pawn.get_component_by_class(unreal.CapsuleComponent)
    st = {"i": -1, "t": 0.0, "len": 0.0, "res": [], "cur": None}

    def nxt():
        st["i"] += 1
        if st["i"] >= len(ANIMS):
            return False
        a = unreal.load_asset(ANIMS[st["i"]])
        mesh.play_animation(a, False)
        mesh.set_play_rate(1.0)
        mesh.set_position(0.0, False)
        st["t"] = 0.0
        st["len"] = a.get_play_length()
        st["cur"] = {"name": a.get_name(), "min": 999.0, "max_low": -999.0, "samples": []}
        return True

    def tick(dt):
        try:
            if st["cur"] is None:
                if not nxt():
                    unreal.unregister_slate_post_tick_callback(st["h"])
                    return
                return
            st["t"] += dt
            floor = pawn.get_actor_location().z - cap.get_scaled_capsule_half_height()
            zs = []
            for b in BONES:
                if mesh.get_bone_index(b) != -1:
                    zs.append(mesh.get_socket_location(b).z - floor)
            low = min(zs) if zs else 0.0
            c = st["cur"]
            c["min"] = min(c["min"], low)
            c["max_low"] = max(c["max_low"], low)
            c["samples"].append(low)
            if st["t"] >= st["len"]:
                s = sorted(c["samples"])
                c["median"] = s[len(s) // 2] if s else 0
                st["res"].append(c)
                st["cur"] = None
        except Exception as e:
            st["res"].append({"name": "ERR " + str(e), "min": 0, "max_low": 0, "median": 0})
            unreal.unregister_slate_post_tick_callback(st["h"])

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    builtins._bb_foot = st
    print("FOOT probe started", len(ANIMS))
else:
    print("bones present:", [b for b in BONES if unreal.GameplayStatics.get_player_pawn(w, 0).get_component_by_class(unreal.SkeletalMeshComponent).get_bone_index(b) != -1])
    for c in B["res"]:
        print("%-40s lowest-foot min %6.1f  median %6.1f  max %6.1f" % (c["name"], c["min"], c.get("median", 0), c["max_low"]))
# [AI] 끝
