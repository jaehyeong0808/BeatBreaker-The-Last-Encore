# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# 2026-12-05: snappier player movement. With the template values (accel 2048, ground friction 8, turn 500 deg/s)
# a direction change kept sliding the old way for ~0.8 s, so W -> D drew a wide arc ("부채꼴로 돈다").
# Measured in PIE (W 1 s, then D): old 60 cm drift / 0.8 s to align, new 27 cm / 0.2 s.
# Same values are in Asset_TestCharacter's constructor; this writes them into the blueprint defaults now.
# 2026-12-06: turn rate 720 (also the speed Leon follows the camera while strafing - see Asset_TestCharacter::Tick),
# strafing itself is switched by C++ at runtime, the defaults stay "orient to movement".
bp = unreal.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = unreal.get_default_object(bp.generated_class())
mv = cdo.get_editor_property("character_movement")
mv.modify()
mv.set_editor_property("max_acceleration", 6000.0)
mv.set_editor_property("ground_friction", 20.0)
mv.set_editor_property("rotation_rate", unreal.Rotator(0, 0, 720.0))
mv.set_editor_property("orient_rotation_to_movement", True)
mv.set_editor_property("use_controller_desired_rotation", False)
mv.set_editor_property("braking_deceleration_walking", 4000.0)
for p in ["max_acceleration", "ground_friction", "rotation_rate", "braking_deceleration_walking", "orient_rotation_to_movement", "use_controller_desired_rotation"]:
    print(p, mv.get_editor_property(p))
unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
print("saved")
# [AI] 끝
