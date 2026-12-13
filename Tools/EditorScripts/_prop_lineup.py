# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
M = ["/Game/Deko_MatrixDemo/City/Meshes/SM_Fence_ChainLink_A03_N1", "/Game/Deko_MatrixDemo/City/Meshes/SM_Fence_ChainLink_B01_N1", "/Game/Deko_MatrixDemo/City/Meshes/SM_Fence_ChainLink_B02_N1",
     "/Game/Deko_MatrixDemo/City/Meshes/SM_Fence_ChainLink_B03_N1", "/Game/Factory_Pack_V1/Meshes/SM_Fence_3_a", "/Game/Factory_Pack_V1/Meshes/SM_Fence_1", "/Game/Factory_Pack_V1/Meshes/SM_fence_2_b",
     "/Game/Factory_Pack_V1/Meshes/SM_Barriere_3", "/Game/Factory_Pack_V1/Meshes/SM_Barriere_4", "/Game/Factory_Pack_V1/Meshes/SM_Barriere_5", "/Game/Factory_Pack_V1/Meshes/SM_Barriere_6",
     "/Game/Factory_Pack_V1/Meshes/SM_Barriere_7_a", "/Game/Factory_Pack_V1/Meshes/SM_Barriere_8", "/Game/Factory_Pack_V1/Meshes/SM_barrier", "/Game/Factory_Pack_V1/Meshes/SM_barrier_2",
     "/Game/AbandonedPowerPlant/Assets/Rubble/SM_Rubble_01", "/Game/AbandonedPowerPlant/Assets/Rubble/SM_Rubble_03", "/Game/Factory_Pack_V1/Meshes/SM_pallet", "/Game/Factory_Pack_V1/Meshes/SM_box", "/Game/Factory_Pack_V1/Meshes/SM__Container"]
tmp = []
x = 1500.0
for i, p in enumerate(M):
    m = unreal.load_asset(p)
    b = m.get_bounding_box()
    ext = b.max - b.min
    print("%-26s size (%.0f, %.0f, %.0f) min (%.0f,%.0f,%.0f)" % (p.split("/")[-1], ext.x, ext.y, ext.z, b.min.x, b.min.y, b.min.z))
    row, col = divmod(i, 5)
    a = eas.spawn_actor_from_object(m, unreal.Vector(1300 + col * 700, -1900 + row * 900 , 13), unreal.Rotator(0, 0, 0))
    a.set_actor_label("TMP_" + p.split("/")[-1])
    tmp.append(a)
builtins._bb_tmp = tmp
st = {"t": 0.0, "n": 0}
builtins._bb_tv = st
def tick(dt):
    st["t"] += dt
    if st["n"] == 0 and st["t"] > 0.3:
        f = unreal.Vector(2700, 1200, 1500)
        ues.set_level_viewport_camera_info(f, unreal.MathLibrary.find_look_at_rotation(f, unreal.Vector(2700, -700, 0)))
        st["n"] = 1; st["t"] = 0
    elif st["n"] == 1 and st["t"] > 1.5:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1600x900"); st["n"] = 2; st["t"] = 0
    elif st["n"] == 2 and st["t"] > 2.0:
        for a in tmp: eas.destroy_actor(a)
        unreal.unregister_slate_post_tick_callback(st["h"])
        print("cleaned")
st["h"] = unreal.register_slate_post_tick_callback(tick)
# [AI] 끝
