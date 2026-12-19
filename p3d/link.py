"""Camera links: the cut between two paper clips is carried by one camera move, like the reference video.
The clip that ends starts the move (slowly, speeding up), the cut lands at the move's fastest moment (motion blur),
the clip that starts finishes the same move (same direction, slowing down) and settles. It feels like one shot.

Moves are named by what the camera does:
  orbit-right / orbit-left   the camera circles around the subject (the picture swings and slides)
  slide-right / slide-left   the camera slides sideways
  roll-cw / roll-ccw         the camera rolls (clockwise / counter-clockwise)
  crane-up / crane-down      the camera rises / sinks
No sound. Frames are RGB (any size)."""
import subprocess, json
import cv2, numpy as np

MOVES = ['orbit-right', 'slide-left', 'roll-cw', 'orbit-left', 'slide-right', 'crane-up', 'roll-ccw', 'crane-down']
HALF = .5          # seconds of the move on each side of the cut
ALIAS = {'orbit right': 'orbit-right', 'orbit left': 'orbit-left', 'slide right': 'slide-right', 'slide left': 'slide-left',
         'roll clockwise': 'roll-cw', 'roll counter-clockwise': 'roll-ccw', 'roll cw': 'roll-cw', 'roll ccw': 'roll-ccw',
         'crane up': 'crane-up', 'crane down': 'crane-down'}


def norm_move(m):
    if not m: return None
    m = str(m).strip().lower().replace('_', '-')
    m = ALIAS.get(m.replace('-', ' '), m)
    return m if m in MOVES else None


def E(u):
    """position along the move (0..1); the speed follows sin³, so the move starts and ends very softly
    and is fastest at the cut (u = 0.5)"""
    u = min(1.0, max(0.0, u)); c = np.cos(np.pi * u)
    return ((1 - c) - (1 - c ** 3) / 3) * .75


# how big each move is (fractions of the frame / degrees), over the whole link
AMP = {'slide': .26, 'orbit_shift': .16, 'orbit_yaw': 16.0, 'roll': 16.0, 'crane': .22}


def _yaw(W, H, deg):
    """the picture swings about its vertical centre line (a camera orbiting around the subject)"""
    if abs(deg) < 1e-3: return np.eye(3)
    f = 1.25 * max(W, H); a = np.radians(deg); cx, cy = W / 2, H / 2
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); dst = []
    for x, y in src:
        X, Y = x - cx, y - cy
        Xr, Zr = X * np.cos(a), X * np.sin(a)
        dst.append([cx + f * Xr / (f + Zr), cy + f * Y / (f + Zr)])
    return cv2.getPerspectiveTransform(src, np.float32(dst))


def _about(W, H, M):
    """M (3x3) applied about the frame centre"""
    T = np.array([[1, 0, W / 2], [0, 1, H / 2], [0, 0, 1]], float); Ti = np.array([[1, 0, -W / 2], [0, 1, -H / 2], [0, 0, 1]], float)
    return T @ M @ Ti


def _covers(M, W, H):
    """does the warped picture cover the whole frame (no empty corner)?"""
    try: Mi = np.linalg.inv(M)
    except np.linalg.LinAlgError: return False
    for x, y in ((0, 0), (W, 0), (W, H), (0, H), (W / 2, 0), (W, H / 2), (W / 2, H), (0, H / 2)):
        p = Mi @ np.array([x, y, 1.0]); p = p[:2] / p[2]
        if p[0] < -.5 or p[0] > W + .5 or p[1] < -.5 or p[1] > H + .5: return False
    return True


def transform(move, W, H, s):
    """the camera's picture transform at position s of the whole move (s = E(u) for the clip that ends,
    E(u) - 1 for the clip that starts: both sides go the same way and meet at the cut)"""
    kind, _, way = move.partition('-')
    sign = 1.0 if way in ('right', 'up', 'cw') else -1.0
    M = np.eye(3)
    if kind == 'slide':                       # the camera slides right: the picture moves left
        M = np.array([[1, 0, -sign * AMP['slide'] * W * s], [0, 1, 0], [0, 0, 1]], float)
    elif kind == 'crane':                     # the camera rises: the picture moves down
        M = np.array([[1, 0, 0], [0, 1, sign * AMP['crane'] * H * s], [0, 0, 1]], float)
    elif kind == 'roll':                      # the camera rolls clockwise: the picture turns counter-clockwise
        a = np.radians(sign * AMP['roll'] * s); c, si = np.cos(a), np.sin(a)
        M = _about(W, H, np.array([[c, si, 0], [-si, c, 0], [0, 0, 1]], float))
    elif kind == 'orbit':                     # around the subject: the picture swings and slides the other way
        Y = _yaw(W, H, -sign * AMP['orbit_yaw'] * s)    # orbiting right brings the right side closer
        Tm = np.array([[1, 0, -sign * AMP['orbit_shift'] * W * s], [0, 1, 0], [0, 0, 1]], float)
        M = Tm @ Y
    # the smallest zoom that leaves no empty corner
    lo, hi = 1.0, 2.2
    if not _covers(M, W, H):
        for _ in range(14):
            mid = (lo + hi) / 2
            S = _about(W, H, np.diag([mid, mid, 1.0]))
            if _covers(M @ S, W, H): hi = mid
            else: lo = mid
        M = M @ _about(W, H, np.diag([hi, hi, 1.0]))
    return M


def _warp(img, M):
    return cv2.warpPerspective(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def _shot(img, move, u0, u1, side):
    """one frame of one side, with the camera's motion blur between u0 and u1 (the frame's exposure)"""
    H, W = img.shape[:2]
    off = 0.0 if side == 'a' else -1.0
    sa, sb = E(u0) + off, E(u1) + off
    # how far a corner travels during the exposure → how many samples
    Ma, Mb = transform(move, W, H, sa), transform(move, W, H, sb)
    pa = Ma @ np.array([W, H, 1.0]); pb = Mb @ np.array([W, H, 1.0]); qa = Ma @ np.array([0, 0, 1.0]); qb = Mb @ np.array([0, 0, 1.0])
    d = max(np.hypot(*(pa[:2] / pa[2] - pb[:2] / pb[2])), np.hypot(*(qa[:2] / qa[2] - qb[:2] / qb[2])))
    n = int(min(18, max(1, np.ceil(d / 5.0))))
    if n == 1: return _warp(img, transform(move, W, H, (sa + sb) / 2))
    acc = np.zeros((H, W, 3), np.float32)
    for k in range(n):
        s = sa + (sb - sa) * (k + .5) / n
        acc += _warp(img, transform(move, W, H, s))
    return (acc / n).astype(np.uint8)


def draw(move, a, b, p, fps=25, half=HALF):
    """the link frame at p (0..1 across the link, the cut at 0.5). a = the clip that ends (its frame now),
    b = the clip that starts (its frame now; before the cut its first frame)"""
    du = 1.0 / (fps * 2 * half)              # one frame in units of p (the exposure: a 360° shutter)
    eps = 1.5 * du                           # a short blend across the cut, hidden by the blur
    u0, u1 = p - du / 2, p + du / 2
    if p < .5 - eps:
        return _shot(a, move, max(0.0, u0), min(.5, u1), 'a')
    if p >= .5 + eps:
        return _shot(b, move, max(.5, u0), min(1.0, u1), 'b')
    fa = _shot(a, move, max(0.0, u0), min(.5, u1), 'a')
    fb = _shot(b, move, max(.5, u0), min(1.0, u1), 'b')
    w = (p - (.5 - eps)) / (2 * eps); w = w * w * (3 - 2 * w)
    return cv2.addWeighted(fa, 1 - w, fb, w, 0)


# ---------------- the clips' own camera motion ----------------
def motion_steps(gray_frames):
    """[(dx, dy, rot_deg, scale)] between consecutive small grey frames: the picture's own motion
    (dx > 0: the picture moves right; rot > 0: it turns clockwise on screen; scale > 1: it grows)"""
    out = []
    for f0, f1 in zip(gray_frames, gray_frames[1:]):
        pts = cv2.goodFeaturesToTrack(f0, 400, .01, 5)
        if pts is None or len(pts) < 12: out.append((0.0, 0.0, 0.0, 1.0)); continue
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(f0, f1, pts, None, winSize=(21, 21), maxLevel=3)
        g = st.ravel() == 1
        if g.sum() < 12: out.append((0.0, 0.0, 0.0, 1.0)); continue
        M, _ = cv2.estimateAffinePartial2D(pts[g], nxt[g], method=cv2.RANSAC, ransacReprojThreshold=2.0)
        if M is None: out.append((0.0, 0.0, 0.0, 1.0)); continue
        h, w = f0.shape[:2]; cx, cy = w / 2, h / 2
        dx = M[0, 0] * cx + M[0, 1] * cy + M[0, 2] - cx; dy = M[1, 0] * cx + M[1, 1] * cy + M[1, 2] - cy
        out.append((float(dx), float(dy), float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), float(np.hypot(M[0, 0], M[1, 0]))))
    return out


def read_small(path, t0, t1, fps=12, width=320):
    """grey frames of a clip between t0 and t1 (s), small"""
    t0 = max(0.0, t0); d = max(.1, t1 - t0)
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', path], capture_output=True, text=True)
    try:
        s = json.loads(r.stdout)['streams'][0]; h = int(round(s['height'] * width / s['width'] / 2) * 2)
    except Exception: h = int(width * 9 / 16)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{d:.3f}', '-i', path, '-an', '-vf', f'fps={fps},scale={width}:{h},format=gray',
                        '-f', 'rawvideo', '-'], capture_output=True)
    n = len(p.stdout) // (width * h)
    return [np.frombuffer(p.stdout[i * width * h:(i + 1) * width * h], np.uint8).reshape(h, width) for i in range(n)], width, h


def summarize(steps, w, h):
    """(move or None, strength): the camera move these steps show, named like the link moves"""
    if not steps: return None, 0.0
    a = np.array(steps); dx, dy, rot = a[:, 0].mean(), a[:, 1].mean(), a[:, 2].mean()
    zoom = np.log(np.clip(a[:, 3], .5, 2)).mean()
    tv = np.hypot(dx / w, dy / w)                         # fraction of the width per frame
    rv = abs(rot) * np.pi / 180 * .5                      # how far the edges travel by turning
    zv = abs(zoom) * .5
    strength = max(tv, rv, zv)
    if strength < .0045: return None, strength
    if rv >= tv and rv >= zv:
        return ('roll-ccw' if rot > 0 else 'roll-cw'), strength   # the picture turns clockwise: the camera rolls the other way
    if zv > tv: return None, strength                     # a push or pull: no sideways direction to carry on
    if abs(dx) >= abs(dy):
        return ('orbit-right' if dx < 0 else 'orbit-left'), strength   # the picture moves left: the camera goes right
    return ('crane-up' if dy > 0 else 'crane-down'), strength


def describe(move):
    return {'orbit-right': 'circles to the right', 'orbit-left': 'circles to the left', 'slide-right': 'slides right', 'slide-left': 'slides left',
            'roll-cw': 'rolls clockwise', 'roll-ccw': 'rolls counter-clockwise', 'crane-up': 'rises', 'crane-down': 'sinks'}.get(move, 'holds still')


def seam_move(a_path, a_end, b_path, b_start=0.0, a_speed=1.0):
    """the move the two clips already make around the cut (the end of a, the start of b), or None"""
    fa, w, h = read_small(a_path, a_end * a_speed - .8, a_end * a_speed + .1)
    fb, w2, h2 = read_small(b_path, b_start, b_start + .8)
    ma, sa = summarize(motion_steps(fa), w, h)
    mb, sb = summarize(motion_steps(fb), w2, h2)
    if ma and (not mb or sa >= sb * .6): return ma, sa, mb, sb
    return (mb if mb else None), sa, mb, sb


def pick(n, seed=0):
    order = list(range(len(MOVES))); np.random.RandomState(seed + 11).shuffle(order)
    return MOVES[order[n % len(order)]]
