"""The owner's 10 saved CapCut transitions, rebuilt for the join (RGB frames, any size).
Every transition is slow and smooth (eased in and out) and has no sound.
draw(name, a, b, p) -> frame: a = the frame of the part that ends, b = the part that starts, p from 0 to 1."""
import cv2, numpy as np

NAMES = ['ui_card_open', 'dynamic_arc', 'echo_shift', 'red_white_bars', 'fade_scan',
         'heat_flash', 'vignette_blend', 'page_turning', 'spaceship_beam', 'black_fade']
# the half-length of each (s): the transition runs from border - h to border + h
HALF = {'ui_card_open': .75, 'page_turning': .75, 'red_white_bars': .7, 'dynamic_arc': .6, 'echo_shift': .6,
        'fade_scan': .65, 'heat_flash': .6, 'vignette_blend': .6, 'spaceship_beam': .6, 'black_fade': .6}
ALIAS = {'sweep': None, 'curtain': 'black_fade', 'fold': 'page_turning'}
BRICK = (168, 56, 31)


def ease(p):  # slow in, slow out
    p = min(1.0, max(0.0, p))
    return .5 - .5 * np.cos(np.pi * p)


def pick(n_border, seed=0):
    """a varied order: never the same one twice in a row"""
    order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    rng = np.random.RandomState(seed + 7)
    rng.shuffle(order)
    return NAMES[order[n_border % len(order)]]


class T:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.XX = (np.arange(W, dtype=np.float32) / W)[None, :]
        self.YY = (np.arange(H, dtype=np.float32) / H)[:, None]
        self.S = min(W, H)

    # helpers
    def blur(self, img, s):
        sm = cv2.resize(img, (self.W // 4, self.H // 4), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), s)
        return cv2.resize(sm, (self.W, self.H), interpolation=cv2.INTER_LINEAR)

    def scale(self, img, s, dx=0):
        M = cv2.getRotationMatrix2D((self.W / 2, self.H / 2), 0, s); M[0, 2] += dx
        return cv2.warpAffine(img, M, (self.W, self.H), borderMode=cv2.BORDER_REFLECT)

    @staticmethod
    def mix(a, b, m):
        m3 = m[..., None] if m.ndim == 2 else m
        return (a.astype(np.float32) * (1 - m3) + b.astype(np.float32) * m3).astype(np.uint8)

    def draw(self, name, a, b, p):
        f = getattr(self, name, None) or self.echo_shift
        return f(a, b, min(1.0, max(0.0, p)))

    # 1. UI Card Open: the next part opens as a thin slit, then a rounded card, then fills the frame over the blurred one before
    def ui_card_open(self, a, b, p):
        W, H = self.W, self.H
        bg = (self.blur(a, 2 + 6 * ease(p)).astype(np.float32) * (1 - .25 * ease(p))).astype(np.uint8)
        if p < .35:
            q = ease(p / .35); cw, ch, fin = .01 + .30 * q, .62, 0.0
        elif p < .7:
            q = ease((p - .35) / .35); cw, ch, fin = .31 + .39 * q, .62 + .10 * q, 0.0
        else:
            q = ease((p - .7) / .3); cw, ch, fin = .70 + .30 * q, .72 + .28 * q, q
        w, h = max(4, int(W * min(1, cw))), max(4, int(H * min(1, ch)))
        s = max(w / W, h / H)
        bs = cv2.resize(b, (int(W * s) + 1, int(H * s) + 1), interpolation=cv2.INTER_AREA)
        y0 = (bs.shape[0] - h) // 2; x0 = (bs.shape[1] - w) // 2
        card = bs[y0:y0 + h, x0:x0 + w]
        r = int(self.S * .032 * (1 - fin))
        mask = np.zeros((h, w), np.uint8)
        cv2.rectangle(mask, (r, 0), (w - r, h), 255, -1); cv2.rectangle(mask, (0, r), (w, h - r), 255, -1)
        if r > 0:
            for cx, cy in [(r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)]:
                cv2.circle(mask, (cx, cy), r, 255, -1, cv2.LINE_AA)
        X, Y = (W - w) // 2, (H - h) // 2
        out = bg.copy()
        sh = np.zeros((H + 60, W), np.uint8); sh[Y + 12:Y + 12 + h, X:X + w] = mask; sh = sh[:H]
        sh = cv2.GaussianBlur(sh, (0, 0), 18).astype(np.float32) / 255 * .45 * (1 - fin)
        out = (out.astype(np.float32) * (1 - sh[..., None])).astype(np.uint8)
        out[Y:Y + h, X:X + w] = self.mix(out[Y:Y + h, X:X + w], card, mask.astype(np.float32) / 255)
        return out

    # 2. Dynamic Arc: a curved colour band sweeps down; the next part follows it
    def dynamic_arc(self, a, b, p, col=None):
        if col is None:
            m = b.reshape(-1, 3).mean(0); hsv = cv2.cvtColor(np.uint8([[m]]), cv2.COLOR_RGB2HSV)[0, 0]
            hsv[1] = max(hsv[1], 150); hsv[2] = 225
            col = tuple(int(x) for x in cv2.cvtColor(np.uint8([[hsv]]), cv2.COLOR_HSV2RGB)[0, 0])
        amp, band = .16, .30
        s = -amp - band + ease(p) * (1 + 2 * amp + band + .05)
        curve = amp * (1 - ((self.XX - .5) / .5) ** 2)
        out = a.copy()
        lead = self.YY < s + band + curve; trail = self.YY < s + curve
        out[lead] = col; out[trail] = b[trail]
        return cv2.GaussianBlur(out, (3, 3), 0)

    # 3. Echo Shift: zoom dissolve with a soft ghost echo
    def echo_shift(self, a, b, p):
        e = ease(p)
        A = self.scale(a, 1 + .06 * e); B = self.scale(b, 1.06 - .06 * e)
        out = cv2.addWeighted(A, 1 - e, B, e, 0)
        g = .28 * np.sin(np.pi * p); off = int(self.W * .03 * (1 - e))
        if g > .01 and off:
            out = cv2.addWeighted(out, 1 - g, self.scale(B, 1.0, off), g, 0)
        return out

    # 4. Red White Bars: a red and a white bar sweep in, split apart and reveal the next part
    def red_white_bars(self, a, b, p):
        W, H = self.W, self.H; RED = (232, 20, 27); WHT = (245, 245, 245); bh = .10
        out = a.copy()
        if p < .4:
            q = ease(p / .4)
            cv2.rectangle(out, (int(W * (1 - q)), int(.36 * H)), (W, int(.46 * H)), RED, -1)
            cv2.rectangle(out, (0, int(.46 * H)), (int(W * q), int(.56 * H)), WHT, -1)
        elif p < .85:
            q = ease((p - .4) / .45)
            top = int(H * (.36 - .36 * q)); rb = top + int(bh * H)
            bot = int(H * (.56 + .44 * q)); wt = bot - int(bh * H)
            if wt > rb: out[rb:wt] = b[rb:wt]
            cv2.rectangle(out, (0, top), (W, rb), RED, -1); cv2.rectangle(out, (0, wt), (W, bot), WHT, -1)
        else:
            q = ease((p - .85) / .15); out = b.copy(); th = int(bh * H * (1 - q))
            if th > 0:
                cv2.rectangle(out, (0, 0), (W, th), RED, -1); cv2.rectangle(out, (0, H - th), (W, H), WHT, -1)
        return out

    # 5. Fade Scan: a soft scan line sweeps across while the next part fades in
    def fade_scan(self, a, b, p):
        e = ease(p); front = -.25 + 1.5 * e
        m = np.clip((front - self.XX) / .25 + 0 * self.YY, 0, 1) * .85 + .15 * e
        out = self.mix(a, b, np.clip(m, 0, 1))
        line = np.exp(-((self.XX - front) / .012) ** 2) * np.sin(np.pi * p) * .5 + 0 * self.YY
        return np.clip(out.astype(np.float32) + line[..., None] * np.float32([255, 245, 235]), 0, 255).astype(np.uint8)

    # 6. Heat Flash: an orange-yellow heat glow swells and fades into the next part
    def heat_flash(self, a, b, p):
        base = a if p < .5 else b; hh = np.sin(np.pi * p) ** 1.3
        glow = self.blur(base, 10)
        blob = np.exp(-(((self.XX - .5) / .45) ** 2 + ((self.YY - .55) / .5) ** 2)).astype(np.float32)
        out = base.astype(np.float32) * (1 - .45 * hh) + glow.astype(np.float32) * .35 * hh
        out += np.float32([255, 160, 40]) * (.7 * hh * (.55 + .45 * blob))[..., None]
        out += 255 * .22 * max(0, hh - .6) / .4
        return np.clip(out, 0, 255).astype(np.uint8)

    # 7. Vignette Blend: a dark vignette closes in, the two parts dissolve, it opens again
    def vignette_blend(self, a, b, p):
        e = ease(p); v = np.sin(np.pi * p)
        out = cv2.addWeighted(a, 1 - e, b, e, 0).astype(np.float32)
        r = np.sqrt(((self.XX - .5) / .5) ** 2 + ((self.YY - .5) / .5) ** 2)
        dark = np.clip((r - (1.1 - .7 * v)) / .5, 0, 1) * .7 * v + .12 * v
        return np.clip(out * (1 - np.clip(dark, 0, 1))[..., None], 0, 255).astype(np.uint8)

    # 8. Page Turning II: the next part swings in from the top-left corner like a turning page, then fills the frame
    def page_turning(self, a, b, p):
        W, H = self.W, self.H; e = ease(p)
        bg = (self.blur(a, 2 + 5 * e).astype(np.float32) * (1 - .3 * e)).astype(np.uint8)
        k = 1 - e  # how far the page still has to turn
        src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        tl = (0, 0)
        tr = (W * (1 - .85 * k), H * .25 * k)
        br = (W * (1 - .7 * k), H * (1 - .55 * k))
        bl = (W * .2 * k, H * (1 - .75 * k))
        dst = np.float32([tl, tr, br, bl])
        M = cv2.getPerspectiveTransform(src, dst)
        page = cv2.warpPerspective(b, M, (W, H), flags=cv2.INTER_LINEAR)
        mask = cv2.warpPerspective(np.full((H, W), 255, np.uint8), M, (W, H))
        sh = cv2.GaussianBlur(np.roll(np.roll(mask, int(self.S * .02), 0), int(self.S * .02), 1), (0, 0), self.S * .02).astype(np.float32) / 255 * .5 * k
        out = (bg.astype(np.float32) * (1 - sh[..., None])).astype(np.uint8)
        # a light fold highlight on the turning page
        shade = (1 - .25 * k * np.clip(1 - (self.XX + self.YY) / 1.2, 0, 1)) + 0 * self.YY
        page = np.clip(page.astype(np.float32) * shade[..., None], 0, 255).astype(np.uint8)
        return self.mix(out, page, mask.astype(np.float32) / 255)

    # 9. Spaceship Beam: a white bloom flash, then the next part comes out of the light
    def spaceship_beam(self, a, b, p):
        base = a if p < .5 else b; hh = np.sin(np.pi * p) ** 1.5
        glow = self.blur(base, 12)
        out = base.astype(np.float32) * (1 - .3 * hh) + glow.astype(np.float32) * .5 * hh + np.float32([235, 242, 255]) * hh * .85
        return np.clip(out, 0, 255).astype(np.uint8)

    # 10. Black Fade: a slow dip to black and back
    def black_fade(self, a, b, p):
        base = a if p < .5 else b
        k = 1 - ease(abs(p - .5) * 2)
        return (base.astype(np.float32) * (1 - .97 * k)).astype(np.uint8)
