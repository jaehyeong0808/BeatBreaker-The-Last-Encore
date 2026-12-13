# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, os
# Makes only Kane's drum-layer sounds (kick / snare / hat) with the synthesiser in the fight sfx script (2026-12-05).
BB_SFX_ONLY = ["SW_BB_DrumKick", "SW_BB_DrumSnare", "SW_BB_DrumHat"]
src = os.path.join(unreal.Paths.project_dir(), "Tools", "ZoneA", "sfx_fight_make" + "." + "py")
exec(compile(open(src, encoding="utf-8").read(), src, "exec"))
# [AI] 끝
