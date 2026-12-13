# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: what is in each loaded level before a uniform world scale (classes, attached actors, move targets).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
from collections import Counter
cnt = {}
for a in eas.get_all_level_actors():
    lvl = a.get_outer().get_outer().get_name()
    cnt.setdefault(lvl, Counter())[a.get_class().get_name()] += 1
    if a.get_attach_parent_actor():
        print("ATTACHED", lvl, a.get_actor_label(), "->", a.get_attach_parent_actor().get_actor_label())
for lvl, c in cnt.items():
    print("LEVEL", lvl, dict(c.most_common()))
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.BBFlagAction):
        mv, mt, pt = a.get_editor_property("move_actor"), a.get_editor_property("move_target"), a.get_editor_property("player_target")
        if mv or pt:
            print("FLAGACT %-26s move %s -> %s | player -> %s" % (a.get_actor_label(), mv.get_actor_label() if mv else None,
                  mt.get_actor_label() if mt else None, pt.get_actor_label() if pt else None))
    if isinstance(a, (unreal.CameraActor,)):
        print("CAMERA", a.get_actor_label(), a.get_actor_location())
# [AI] 끝
