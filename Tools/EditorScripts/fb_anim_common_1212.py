# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-12) Shared helpers for the accident-flashback acting clips (leon_console_anim_1212, kane_hold_heavy_1212).
# Imported by those scripts (sys.path), not run on its own.
# Convention (leon_Skeleton, Mixamo names): component space = actor space, +Y forward, +Z up.
M = unreal.MathLibrary
AL = unreal.AnimationLibrary
eal = unreal.EditorAssetLibrary
FPS = 30.0
IDLE = "/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo"


def V(x, y, z): return unreal.Vector(x, y, z)
def add(a, b): return V(a.x + b.x, a.y + b.y, a.z + b.z)
def sub(a, b): return V(a.x - b.x, a.y - b.y, a.z - b.z)
def mul(a, s): return V(a.x * s, a.y * s, a.z * s)
def dot(a, b): return a.x * b.x + a.y * b.y + a.z * b.z
def cross(a, b): return M.cross_vector_vector(a, b)
def qmul(a, b): return M.multiply_quat_quat(a, b)
def norm(v):
    l = math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z) or 1.0
    return V(v.x / l, v.y / l, v.z / l)
def ortho(v, ax): return norm(sub(v, mul(ax, dot(v, ax))))
def aa(axis, deg):
    a = norm(axis); h = math.radians(deg) * 0.5; s = math.sin(h)
    return unreal.Quat(a.x * s, a.y * s, a.z * s, math.cos(h))
def between(a, b): return M.quat_find_between_vectors(a, b)
def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


class Clip:
    """Per-frame local bone transforms from a source clip, edited in component space, written to a new sequence."""

    def __init__(self, src_path, dst_path, seconds):
        self.src = unreal.load_asset(src_path)
        self.dst_path = dst_path
        if eal.does_asset_exist(dst_path):
            self.seq = unreal.load_asset(dst_path)
        else:
            self.seq = eal.duplicate_asset(src_path, dst_path)
        self.n = int(round(seconds * FPS)) + 1
        self.src_keys = AL.get_num_keys(self.src)
        skel = self.src.get_editor_property("skeleton")
        ref = unreal.AnimPoseExtensions.get_reference_pose(skel)
        self.bones = [str(b) for b in unreal.AnimPoseExtensions.get_bone_names(ref)]

    def local(self, bone, f):
        """local transform of `bone` in source frame f (wraps around the source clip)"""
        return AL.get_bone_pose_for_frame(self.src, bone, f % self.src_keys, False)

    def write(self, frames, names, label):
        """frames: list of {bone: (loc Vector, rot Quat)} for the bones in `names`"""
        ctrl = self.seq.controller
        ctrl.open_bracket(label, False)
        ctrl.set_frame_rate(unreal.FrameRate(30, 1), False)
        ctrl.set_number_of_frames(unreal.FrameNumber(len(frames) - 1), False)
        for b in self.bones:
            if b in names:
                P = [fr[b][0] for fr in frames]; R = [fr[b][1] for fr in frames]
            else:
                P, R = [], []
                for i in range(len(frames)):
                    t = self.local(b, i)
                    P.append(t.translation); R.append(t.rotation)
            S = [V(1, 1, 1)] * len(frames)
            if not ctrl.set_bone_track_keys(b, P, R, S, False):
                print("FAILED", b)
        ctrl.close_bracket(False)
        try:
            AL.remove_all_animation_notify_tracks(self.seq)
        except Exception:
            pass
        self.seq.set_editor_property("enable_root_motion", False)
        eal.save_asset(self.dst_path)
        print("saved", self.dst_path, "frames", len(frames), "len %.2f" % self.seq.get_play_length())


def two_bone(S0, la, lb, target, pole):
    """shoulder/hip S0, segment lengths, target -> (elbow/knee point, reached end point, reach used)"""
    dv = sub(target, S0)
    full = dv.length()
    d = max(abs(la - lb) + 1.0, min(la + lb - 0.3, full))
    u = norm(dv)
    pd = dot(pole, u)
    v = norm(sub(pole, mul(u, pd)))
    x = (la * la - lb * lb + d * d) / (2.0 * d)
    y = math.sqrt(max(0.0, la * la - x * x))
    E = add(S0, add(mul(u, x), mul(v, y)))
    return E, add(S0, mul(u, d)), full / (la + lb)


def aim_chain(parent_q, loc_a, loc_b, loc_c, A0, E, H):
    """rotations for a two-bone chain: upper bone (local loc_a: its own offset; loc_b: child offset), lower bone,
    so that upper points A0->E and lower E->H. Returns component rotations (qa, qb)."""
    qa0 = qmul(parent_q, loc_a.rotation)
    a_dir = norm(qa0.rotate_vector(loc_b.translation))
    qa = qmul(between(a_dir, norm(sub(E, A0))), qa0)
    qb0 = qmul(qa, loc_b.rotation)
    b_dir = norm(qb0.rotate_vector(loc_c.translation))
    qb = qmul(between(b_dir, norm(sub(H, E))), qb0)
    return qa, qb
# [AI] 끝
