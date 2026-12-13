# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# (2026-12-08) Re-scale the cut-out kit without cutting again: KaneDrums_* actor scale, Col_Detail_06 (from its
# "bborig:" tag), TP_KaneDrums. Afterwards rebuild the sit/play anim with HIP = seat height + 8.
S = float("__S__") if "__S__"[0] != "_" else 0.58
P = unreal.Vector(11286.5, -513.5, 147.0)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in acts.items():
    if lab.startswith("KaneDrums_"):
        a.set_actor_location(P, False, False)
        a.set_actor_scale3d(unreal.Vector(S, S, S))
c6 = acts["Col_Detail_06"]
orig = [str(t) for t in c6.tags if str(t).startswith("bborig:")][0]
v = [float(x) for x in orig[7:].split(",")]
c6.set_actor_location(unreal.Vector(P.x + (v[0] - P.x) * S, P.y + (v[1] - P.y) * S, v[2]), False, False)
c6.set_actor_scale3d(unreal.Vector(v[3] * S, v[4] * S, v[5]))
acts["TP_KaneDrums"].set_actor_location(unreal.Vector(P.x + (11418.0 - P.x) * S, P.y + (-490.0 - P.y) * S, P.z), False, False)
seat = P.z + (222.0 - P.z) * S
print("S", S, "seat height %.1f -> HIP %.1f" % (seat - P.z, seat - P.z + 8.0), "TP", acts["TP_KaneDrums"].get_actor_location(),
      "col6", c6.get_actor_location(), c6.get_actor_scale3d())
# [AI] 끝
