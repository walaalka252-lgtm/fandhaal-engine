"""Seamless cuts between two paper clips whose camera move runs across the cut (TRANSITION OUT → TRANSITION IN).
The join does not cut blindly: it measures the camera motion (optical flow) and how hidden the frame is (blur / cover)
at the end of clip A and the start of clip B, picks the pair of moments where the frame is most hidden and the move
goes the same way at about the same speed, puts the cut there, and blends the two over a few frames with motion blur
along that move, so no cut is seen."""
import subprocess, numpy as np, cv2

SW = 320  # analysis width


def frames(path, t0, t1, fps):
    t0 = max(0.0, t0); n = max(1, int(round((t1 - t0) * fps)))
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', path, '-an', '-vf', f'fps={fps},scale={SW}:-2,format=gray',
           '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
    r = subprocess.run(cmd, capture_output=True)
    # height from the aspect
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', path], capture_output=True, text=True)
    try:
        w, h = [int(x) for x in pr.stdout.strip().split(',')[:2]]; sh = int(round(SW * h / w / 2)) * 2
    except Exception:
        sh = SW * 9 // 16
    b = r.stdout; k = len(b) // (SW * sh)
    return [np.frombuffer(b[i * SW * sh:(i + 1) * SW * sh], np.uint8).reshape(sh, SW) for i in range(k)], t0


def analyse(path, t0, t1, fps):
    """per frame: (clip time, sharpness, flow vx, flow vy) — flow in frame-widths per second"""
    fr, t0 = frames(path, t0, t1, fps)
    out = []
    for i, f in enumerate(fr):
        sharp = float(cv2.Laplacian(f, cv2.CV_32F).var())
        vx = vy = 0.0
        if i > 0:
            fl = cv2.calcOpticalFlowFarneback(fr[i - 1], f, None, .5, 3, 21, 3, 5, 1.1, 0)
            vx = float(np.median(fl[..., 0])) * fps / SW; vy = float(np.median(fl[..., 1])) * fps / SW
        elif len(fr) > 1:
            fl = cv2.calcOpticalFlowFarneback(f, fr[1], None, .5, 3, 21, 3, 5, 1.1, 0)
            vx = float(np.median(fl[..., 0])) * fps / SW; vy = float(np.median(fl[..., 1])) * fps / SW
        out.append((t0 + i / fps, sharp, vx, vy))
    return out


def best_cut(pa, a0, a1, pb, b0, b1, fps):
    """→ dict(ca, cb, v=(vx, vy), match): the moment of A (in [a0, a1]) and of B (in [b0, b1]) to cut between"""
    A = analyse(pa, a0, a1, fps); B = analyse(pb, b0, b1, fps)
    if not A or not B: return None
    sa = np.array([x[1] for x in A]); sb = np.array([x[1] for x in B])
    ref = max(np.percentile(np.concatenate([sa, sb]), 90), 1e-3)
    best = None
    for ta, s1, ax, ay in A:
        for tb, s2, bx, by in B:
            va, vb = np.hypot(ax, ay), np.hypot(bx, by)
            cover = (s1 + s2) / ref                     # lower = more hidden (blur, a sheet over the lens)
            if va > .05 and vb > .05:
                cos = (ax * bx + ay * by) / (va * vb)
                dirc = (1 - cos) * 1.5 + abs(np.log(va / vb)) * .4   # same way, about the same speed
            elif va > .05 or vb > .05:
                dirc = .6                                 # one moves, the other does not
            else:
                dirc = .3
            c = cover + dirc
            if best is None or c < best[0]:
                best = (c, ta, tb, (ax + bx) / 2, (ay + by) / 2, dirc)
    c, ta, tb, vx, vy, dirc = best
    return {'ca': float(ta), 'cb': float(tb), 'v': (float(vx), float(vy)), 'match': float(dirc), 'cost': float(c)}


def smear(img, vx, vy, k):
    """motion blur along (vx, vy) (frame-widths per second), strength k in [0, 1]"""
    H, W = img.shape[:2]
    L = int(min(.06 * W, np.hypot(vx, vy) * W * .04 + .012 * W) * k)
    if L < 3: return img
    sm = cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA); L = max(3, L // 2) | 1
    ker = np.zeros((L, L), np.float32); ang = np.arctan2(vy, vx) if (vx or vy) else 0.0
    c = L // 2; dx, dy = np.cos(ang) * c, np.sin(ang) * c
    cv2.line(ker, (int(c - dx), int(c - dy)), (int(c + dx), int(c + dy)), 1.0, 1, cv2.LINE_AA)
    ker /= max(ker.sum(), 1e-6)
    sm = cv2.filter2D(sm, -1, ker, borderType=cv2.BORDER_REFLECT)
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)


def blend(a, b, p, v):
    """the cut itself: A into B over a few frames, smeared along the move (strongest at the cut)"""
    e = .5 - .5 * np.cos(np.pi * min(1, max(0, p)))
    k = np.sin(np.pi * min(1, max(0, p)))
    return cv2.addWeighted(smear(a, v[0], v[1], k), 1 - e, smear(b, v[0], v[1], k), e, 0)
