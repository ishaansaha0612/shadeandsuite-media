"""Render a Shade & Suite reel from a JSON spec.

usage: python3 render.py spec.json out_dir/

Writes out_dir/<id>.mp4 (1080x1920, 30fps, H.264 + AAC), <id>_cover.jpg,
<id>_sheet.jpg (contact sheet for review) and <id>_meta.json.

All text is kept inside Instagram's Reels safe zone: x 72..850, y 250..1420.
"""
import json, math, os, subprocess, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
sys.path.insert(0, HERE)
import music  # noqa: E402

W, H, FPS = 1080, 1920, 30
SAFE = (72, 250, 850, 1420)  # left, top, right, bottom
CX = (SAFE[0] + SAFE[2]) // 2

INK, VIOLET, MIST, HONEY, MUTED, WHITE = "#24202E", "#5E3F96", "#F2EFF6", "#C8994C", "#625B70", "#FFFFFF"
THEMES = {
    "light": dict(bg=MIST, fg=INK, acc=VIOLET, sub=MUTED, card=WHITE, blob=(94, 63, 150, 46)),
    "dark": dict(bg=INK, fg=MIST, acc=HONEY, sub="#B9B2C6", card="#332D40", blob=(94, 63, 150, 110)),
    "violet": dict(bg=VIOLET, fg=WHITE, acc="#F1D7A0", sub="#DCD2EE", card="#6E50A6", blob=(200, 153, 76, 70)),
}


def rgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


@lru_cache(maxsize=None)
def disp(size, w=700):
    f = ImageFont.truetype(os.path.join(ASSETS, "bricolage.ttf"), size)
    f.set_variation_by_axes([w])
    return f


@lru_cache(maxsize=None)
def body(size, w=500):
    f = ImageFont.truetype(os.path.join(ASSETS, "figtree.ttf"), size)
    f.set_variation_by_axes([w])
    return f


def ease_out(x):
    x = min(1, max(0, x))
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def spring(x):
    """0->1 with a small overshoot."""
    x = min(1, max(0, x))
    return 1 - math.exp(-6 * x) * math.cos(9 * x) if x < 1 else 1


_measure = ImageDraw.Draw(Image.new("RGB", (10, 10)))


def tw(text, f):
    return _measure.textlength(text, font=f)


def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(lines_or_text, maxw, maxh, start, minsize, fontfn, lh=1.08):
    """Largest font size where the text fits maxw x maxh. Returns (font, lines)."""
    if isinstance(lines_or_text, list):  # keep author's line breaks whole when possible
        size = start
        while size >= max(minsize, 76):
            f = fontfn(size)
            if all(tw(l, f) <= maxw for l in lines_or_text) and len(lines_or_text) * size * lh <= maxh:
                return f, list(lines_or_text), size
            size -= 4
    size = start
    while size >= minsize:
        f = fontfn(size)
        if isinstance(lines_or_text, list):
            lines = []
            for ln in lines_or_text:
                lines += wrap(ln, f, maxw)
        else:
            lines = wrap(lines_or_text, f, maxw)
        if all(tw(l, f) <= maxw for l in lines) and len(lines) * size * lh <= maxh:
            return f, lines, size
        size -= 4
    f = fontfn(minsize)
    return f, (wrap(" ".join(lines_or_text), f, maxw) if isinstance(lines_or_text, list) else wrap(lines_or_text, f, maxw)), minsize


# ---------- shared layers ----------

@lru_cache(maxsize=None)
def blob_layer(theme):
    th = THEMES[theme]
    s = 1400
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((400, 400, s - 400, s - 400), fill=th["blob"])
    return im.filter(ImageFilter.GaussianBlur(130))


def background(theme, t, seed):
    th = THEMES[theme]
    im = Image.new("RGBA", (W, H), rgb(th["bg"]))
    b = blob_layer(theme)
    ph = seed * 1.7
    x = int(380 + 260 * math.sin(t * 0.35 + ph))
    y = int(300 + 520 * (0.5 + 0.5 * math.sin(t * 0.23 + ph * 0.5)))
    im.alpha_composite(b, (x - 700, y - 700))
    x2 = int(-120 + 200 * math.cos(t * 0.29 + ph))
    im.alpha_composite(b, (x2 - 600, 1180 - 700))
    return im


@lru_cache(maxsize=None)
def logo_circle(d):
    lg = Image.open(os.path.join(ASSETS, "logo.jpg")).convert("RGB").resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d, d), fill=255)
    out = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    out.paste(lg, (0, 0), m)
    return out


@lru_cache(maxsize=None)
def screen(name):
    return Image.open(os.path.join(ASSETS, name + ".png")).convert("RGB")


@lru_cache(maxsize=None)
def phone_frame(h):
    sh_h = int(h * 0.94)
    sw = int(sh_h * 530 / 1148)
    bez = 20
    fw, fh = sw + bez * 2, sh_h + bez * 2
    fr = Image.new("RGBA", (fw + 120, fh + 120), (0, 0, 0, 0))
    shadow = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((60, 84, 60 + fw, 84 + fh), 66, fill=(20, 16, 28, 90))
    fr.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(26)))
    ImageDraw.Draw(fr).rounded_rectangle((60, 60, 60 + fw, 60 + fh), 66, fill=rgb(INK))
    mask = Image.new("L", (sw, sh_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw, sh_h), 46, fill=255)
    return fr, (60 + bez, 60 + bez), (sw, sh_h), mask


# ---------- caption pill ----------

def caption(im, text, t, theme, appear=0.15):
    if not text:
        return
    th = THEMES[theme]
    k = ease_out((t - appear) / 0.25)
    if k <= 0:
        return
    f, lines, size = fit(text, 700, 150, 46, 34, lambda s: body(s, 650), 1.25)
    d = ImageDraw.Draw(im, "RGBA")
    lh = int(size * 1.25)
    boxh = lh * len(lines) + 40
    widest = max(tw(l, f) for l in lines)
    boxw = widest + 56
    x0 = CX - boxw / 2
    y1 = SAFE[3] - int((1 - k) * 18)
    y0 = y1 - boxh
    pill = rgb(INK, int(230 * k)) if theme != "dark" else rgb("#FFFFFF", int(240 * k))
    col = rgb(WHITE, int(255 * k)) if theme != "dark" else rgb(INK, int(255 * k))
    d.rounded_rectangle((x0, y0, x0 + boxw, y1), 26, fill=pill)
    for i, l in enumerate(lines):
        d.text((CX - tw(l, f) / 2, y0 + 20 + i * lh), l, font=f, fill=col)


# ---------- scenes ----------

def words_layout(lines, f, size, x, y, lh, align="left", maxw=None):
    """Returns [(word, x, y)] for each word."""
    out = []
    for i, ln in enumerate(lines):
        lw = tw(ln, f)
        lx = x if align == "left" else CX - lw / 2
        cx = lx
        for w in ln.split():
            out.append((w, cx, y + i * lh))
            cx += tw(w + " ", f)
    return out


def norm(w):
    return "".join(ch for ch in w.lower() if ch.isalnum() or ch in "$%")


def s_hook(im, t, dur, sc, theme, ev):
    th = THEMES[theme]
    d = ImageDraw.Draw(im, "RGBA")
    accents = {norm(a) for a in sc.get("accent", [])}
    top = 330
    if sc.get("kicker"):
        k = 1.0
        kf = body(46, 750)
        d.text((SAFE[0], top - int(10 * (1 - k))), sc["kicker"], font=kf, fill=rgb(th["acc"], int(255 * k)))
        top += 90
    f, lines, size = fit(sc["lines"], SAFE[2] - SAFE[0], 820, 150, 80, lambda s: disp(s, 720), 1.04)
    lh = int(size * 1.04)
    # vertical centring inside the available block
    block = lh * len(lines)
    y0 = top + max(0, (820 - block) // 3)
    words = words_layout(lines, f, size, SAFE[0], y0, lh)
    step = min(0.05, 0.4 / max(1, len(words)))
    te = t + 0.42  # hook is already on screen at frame 0
    for i, (w, x, y) in enumerate(words):
        k = (te - i * step) / 0.32
        if k <= 0:
            continue
        s = spring(k)
        a = int(255 * min(1, k * 2))
        col = th["acc"] if norm(w) in accents else th["fg"]
        d.text((x, y + (1 - s) * 60), w, font=f, fill=rgb(col, a))
    if sc.get("sub"):
        k = ease_out((t - 0.9) / 0.35)
        sf = body(46, 500)
        sl = wrap(sc["sub"], sf, SAFE[2] - SAFE[0])
        yy = y0 + block + 50
        for i, l in enumerate(sl):
            d.text((SAFE[0], yy + i * 60 + (1 - k) * 20), l, font=sf, fill=rgb(th["sub"], int(255 * k)))


def s_dms(im, t, dur, sc, theme, ev):
    th = THEMES[theme]
    d = ImageDraw.Draw(im, "RGBA")
    msgs = sc["messages"]
    px0, py0, px1, py1 = SAFE[0], 270, SAFE[2], 1230
    d.rounded_rectangle((px0, py0, px1, py1), 44, fill=rgb(th["card"]))
    hf = body(40, 750)
    d.text((px0 + 40, py0 + 34), sc.get("title", "Message requests"), font=hf, fill=rgb(INK if theme != "dark" else MIST))
    gap = (dur - 0.4) / (len(msgs) + 0.5)
    shown = sum(1 for i in range(len(msgs)) if t >= 0.25 + i * gap)
    count = sc.get("count_start", 12) + shown * sc.get("count_step", 3)
    badge = f"{count}"
    bf = body(34, 800)
    bw = tw(badge, bf) + 36
    d.rounded_rectangle((px1 - 40 - bw, py0 + 32, px1 - 40, py0 + 82), 25, fill=rgb("#E0453A"))
    d.text((px1 - 40 - bw + 18, py0 + 37), badge, font=bf, fill=rgb(WHITE))
    d.line((px0 + 30, py0 + 112, px1 - 30, py0 + 112), fill=rgb(MUTED, 60), width=2)
    mf = body(36, 500)
    nf = body(28, 700)
    y = py0 + 140
    for i, m in enumerate(msgs):
        start = 0.25 + i * gap
        if t < start:
            break
        if abs(t - start) < 1 / FPS / 2 + 1e-6 or (start <= t < start + 1 / FPS):
            pass
        k = spring((t - start) / 0.3)
        name, text = m
        lines = wrap(text, mf, 520)
        bh = 46 * len(lines) + 34
        x = px0 + 36
        # avatar
        av = 64
        hue = [VIOLET, HONEY, "#3E8E7E", "#C0587E", "#4C6FB5"][i % 5]
        d.ellipse((x, y + 30, x + av, y + 30 + av), fill=rgb(hue, int(255 * min(1, k))))
        d.text((x + av / 2 - tw(name[1].upper(), body(30, 800)) / 2, y + 44), name[1].upper(), font=body(30, 800), fill=rgb(WHITE))
        bx = x + av + 18
        d.text((bx + 4, y), name, font=nf, fill=rgb(MUTED, int(255 * min(1, k))))
        by = y + 36
        scale = 0.85 + 0.15 * k
        bw = max(tw(l, mf) for l in lines) + 44
        d.rounded_rectangle((bx, by, bx + bw * scale, by + bh * scale), 30, fill=rgb("#ECE8F2" if theme != "dark" else "#463E56", int(255 * min(1, k))))
        if k > 0.6:
            for j, l in enumerate(lines):
                d.text((bx + 22, by + 16 + j * 46), l, font=mf, fill=rgb(INK if theme != "dark" else MIST))
        y += bh + 74
        if y > py1 - 120:
            break


def s_phone(im, t, dur, sc, theme, ev):
    th = THEMES[theme]
    head = sc.get("headline")  # result-first opener: hook text on screen at frame 0, phone below
    top_y = 250
    if head:
        hd = ImageDraw.Draw(im, "RGBA")
        accents = {norm(a) for a in sc.get("accent", [])}
        hf, hl, hs = fit(head, SAFE[2] - SAFE[0], 300, 92, 60, lambda s: disp(s, 720), 1.04)
        hlh = int(hs * 1.04)
        for (w, x, y) in words_layout(hl, hf, hs, SAFE[0], 262, hlh):
            col = th["acc"] if norm(w) in accents else th["fg"]
            hd.text((x, y), w, font=hf, fill=rgb(col))
        top_y = 262 + hlh * len(hl) + 30
    fr, (sx, sy), (sw, sh), mask = phone_frame(int((1400 - top_y - 60) / 0.94) if head else 880)
    screens = sc["screens"]
    per = dur / len(screens)
    idx = min(len(screens) - 1, int(t / per))
    local = t - idx * per
    scr = Image.new("RGB", (sw, sh), "white")
    cur = screen(screens[idx]).resize((sw, sh), Image.LANCZOS)
    tr = 0.38
    if idx > 0 and local < tr:
        prev = screen(screens[idx - 1]).resize((sw, sh), Image.LANCZOS)
        k = ease_io(local / tr)
        scr = Image.blend(prev, cur, k)  # clean crossfade: no clipped sticky bars
    else:
        scr.paste(cur, (0, 0))
    phone = fr.copy()
    phone.paste(scr, (sx, sy), mask)
    # tap ripple
    tap = sc.get("tap")
    if tap and tap[2] <= t < tap[2] + 0.6:
        k = (t - tap[2]) / 0.6
        pd = ImageDraw.Draw(phone, "RGBA")
        cx_, cy_ = sx + tap[0] * sw, sy + tap[1] * sh
        r = 20 + 60 * k
        pd.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=(255, 255, 255, int(150 * (1 - k))))
        pd.ellipse((cx_ - 22, cy_ - 22, cx_ + 22, cy_ + 22), fill=(255, 255, 255, int(200 * (1 - k))))
    k = 1.0 if head else ease_out(t / 0.4)
    scale = 0.92 + 0.08 * k + 0.015 * (t / dur)
    pw, ph_ = int(phone.width * scale), int(phone.height * scale)
    phone = phone.resize((pw, ph_), Image.BILINEAR)
    x = CX - pw // 2
    y = (top_y + 4 - 50 if head else 250) + int((1 - k) * 80)
    im.alpha_composite(phone, (x, y))
    if sc.get("label", True):
        d = ImageDraw.Draw(im, "RGBA")
        lab = sc.get("label_text", "Sample site for a made-up stylist")
        lf = body(26, 600)
        d.text((CX - tw(lab, lf) / 2, top_y - 8 if head else 252), lab, font=lf, fill=rgb(th["sub"], 230))


def s_statement(im, t, dur, sc, theme, ev):
    th = THEMES[theme]
    d = ImageDraw.Draw(im, "RGBA")
    f, lines, size = fit(sc["text"], SAFE[2] - SAFE[0], 760, 118, 64, lambda s: disp(s, 680), 1.08)
    lh = int(size * 1.08)
    block = lh * len(lines)
    y0 = 300 + max(0, (900 - block) // 2) - 60
    words = words_layout(lines, f, size, SAFE[0], y0, lh)
    accents = {norm(a) for a in sc.get("accent", [])}
    prog = (t - 0.1) / max(0.5, dur * 0.6)
    n = len(words)
    k0 = ease_out(t / 0.25)
    for i, (w, x, y) in enumerate(words):
        lit = prog * n - i
        a = 255 if lit >= 1 else int(255 * (0.28 + 0.72 * max(0, lit)))
        col = th["acc"] if norm(w) in accents and lit >= 1 else th["fg"]
        d.text((x, y + (1 - k0) * 30), w, font=f, fill=rgb(col, int(a * k0)))
    if sc.get("sub"):
        k = ease_out((t - dur * 0.55) / 0.3)
        sf = body(44, 500)
        for i, l in enumerate(wrap(sc["sub"], sf, SAFE[2] - SAFE[0])):
            d.text((SAFE[0], y0 + block + 40 + i * 58), l, font=sf, fill=rgb(th["sub"], int(255 * k)))


def s_checklist(im, t, dur, sc, theme, ev):
    th = THEMES[theme]
    d = ImageDraw.Draw(im, "RGBA")
    tf, tl, ts = fit(sc["title"], SAFE[2] - SAFE[0], 300, 110, 64, lambda s: disp(s, 700), 1.05)
    k0 = ease_out(t / 0.3)
    for i, l in enumerate(tl):
        d.text((SAFE[0], 300 + i * int(ts * 1.05) + (1 - k0) * 30), l, font=tf, fill=rgb(th["fg"], int(255 * k0)))
    y = 300 + len(tl) * int(ts * 1.05) + 60
    items = sc["items"]
    gap = (dur - 0.7) / (len(items) + 0.3)
    f = body(58, 650)
    for i, it in enumerate(items):
        st = 0.45 + i * gap
        k = ease_out((t - st) / 0.28)
        if k <= 0:
            continue
        lines = wrap(it, f, SAFE[2] - SAFE[0] - 110)
        bx = SAFE[0]
        d.rounded_rectangle((bx, y + 4, bx + 68, y + 72), 22, fill=rgb(th["acc"], int(255 * k)))
        # check mark
        ck = ease_out((t - st - 0.12) / 0.2)
        if ck > 0:
            p1, p2, p3 = (bx + 16, y + 34), (bx + 28, y + 48), (bx + 50, y + 18)
            col = rgb(WHITE if theme != "violet" else INK)
            if ck < 0.5:
                e = (p1[0] + (p2[0] - p1[0]) * ck * 2, p1[1] + (p2[1] - p1[1]) * ck * 2)
                d.line((p1, e), fill=col, width=8)
            else:
                e = (p2[0] + (p3[0] - p2[0]) * (ck - .5) * 2, p2[1] + (p3[1] - p2[1]) * (ck - .5) * 2)
                d.line((p1, p2, e), fill=col, width=8, joint="curve")
        for j, l in enumerate(lines):
            d.text((bx + 100 + (1 - k) * 30, y + j * 70), l, font=f, fill=rgb(th["fg"], int(255 * k)))
        y += 70 * len(lines) + 56


def s_number(im, t, dur, sc, theme, ev):
    th = THEMES[theme]
    d = ImageDraw.Draw(im, "RGBA")
    val = sc["value"]
    k = ease_out(t / min(1.0, dur * 0.5))
    shown = int(round(val * k)) if not sc.get("static") else val
    txt = f"{sc.get('prefix', '')}{shown:,}{sc.get('suffix', '')}"
    full = f"{sc.get('prefix', '')}{val:,}{sc.get('suffix', '')}"
    f, _, size = fit(full, SAFE[2] - SAFE[0], 330, 300, 120, lambda s: disp(s, 760), 1.0)
    y = 420
    if sc.get("above"):
        af = body(48, 650)
        a = ease_out(t / 0.3)
        for i, l in enumerate(wrap(sc["above"], af, SAFE[2] - SAFE[0])):
            d.text((SAFE[0], 330 + i * 62), l, font=af, fill=rgb(th["sub"], int(255 * a)))
        y = 330 + 62 * len(wrap(sc["above"], af, SAFE[2] - SAFE[0])) + 30
    d.text((SAFE[0], y), txt, font=f, fill=rgb(th["acc"]))
    lf, ll, ls = fit(sc.get("label", ""), SAFE[2] - SAFE[0], 420, 76, 48, lambda s: disp(s, 650), 1.1)
    k2 = ease_out((t - 0.5) / 0.35)
    for i, l in enumerate(ll):
        d.text((SAFE[0], y + size * 1.02 + 30 + i * int(ls * 1.1) + (1 - k2) * 24), l, font=lf, fill=rgb(th["fg"], int(255 * k2)))


def s_versus(im, t, dur, sc, theme, ev):
    th = THEMES[theme]
    d = ImageDraw.Draw(im, "RGBA")
    a, b = sc["a"], sc["b"]
    f = body(46, 550)
    hf = body(46, 800)

    def card(y, data, k, good):
        if k <= 0:
            return y
        x0, x1 = SAFE[0], SAFE[2]
        lines = []
        for it in data["items"]:
            lines.append(wrap(it, f, x1 - x0 - 140))
        h = 120 + sum(len(l) * 58 + 24 for l in lines) + 10
        yy = y + (1 - k) * 60
        fill = rgb(th["card"], int(255 * k)) if not good else rgb(VIOLET if theme != "violet" else WHITE, int(255 * k))
        tc = th["fg"] if not good else (WHITE if theme != "violet" else INK)
        if theme == "light" and not good:
            tc = INK
        d.rounded_rectangle((x0, yy, x1, yy + h), 36, fill=fill)
        d.text((x0 + 40, yy + 34), data["title"], font=hf, fill=rgb(tc, int(255 * k)))
        cy = yy + 104
        for ls in lines:
            mark = "✓" if good else "✕"
            mc = HONEY if good else "#D0675B"
            d.ellipse((x0 + 40, cy + 8, x0 + 76, cy + 44), fill=rgb(mc, int(255 * k)))
            sym = body(26, 900)
            sy_ = "+" if good else "–"
            d.text((x0 + 58 - tw(sy_, sym) / 2, cy + 9), sy_, font=sym, fill=rgb(WHITE))
            for j, l in enumerate(ls):
                d.text((x0 + 100, cy + j * 58), l, font=f, fill=rgb(tc, int(255 * k)))
            cy += len(ls) * 58 + 24
        return yy + h

    y_end = card(280, a, ease_out(t / 0.35), False)
    card(y_end + 40, b, ease_out((t - dur * 0.42) / 0.35), True)


def s_cta(im, t, dur, sc, theme, ev):
    th = THEMES[theme]
    d = ImageDraw.Draw(im, "RGBA")
    k = ease_out(t / 0.35)
    lg = logo_circle(170)
    im.alpha_composite(lg, (SAFE[0], 300 + int((1 - k) * 30)))
    hf = body(40, 750)
    d.text((SAFE[0] + 200, 340), "Shade & Suite", font=hf, fill=rgb(th["fg"], int(255 * k)))
    d.text((SAFE[0] + 200, 392), "@shadeandsuite", font=body(34, 500), fill=rgb(th["sub"], int(255 * k)))
    f, lines, size = fit(sc["big"], SAFE[2] - SAFE[0], 420, 140, 80, lambda s: disp(s, 760), 1.02)
    y = 540
    for i, l in enumerate(lines):
        kk = spring((t - 0.15 - i * 0.1) / 0.35)
        if kk > 0:
            d.text((SAFE[0], y + i * int(size * 1.02) + (1 - kk) * 50), l, font=f, fill=rgb(th["acc"] if i == len(lines) - 1 else th["fg"], int(255 * min(1, kk * 1.6))))
    y += len(lines) * int(size * 1.02) + 40
    sf = body(46, 500)
    k2 = ease_out((t - 0.55) / 0.35)
    for i, l in enumerate(wrap(sc.get("sub", ""), sf, SAFE[2] - SAFE[0])):
        d.text((SAFE[0], y + i * 60), l, font=sf, fill=rgb(th["sub"], int(255 * k2)))
    y += 60 * len(wrap(sc.get("sub", ""), sf, SAFE[2] - SAFE[0])) + 50
    if sc.get("button"):
        bf = body(44, 800)
        bw = tw(sc["button"], bf) + 90
        pulse = 1 + 0.035 * math.sin(t * 7) * (t > 0.9)
        k3 = ease_out((t - 0.8) / 0.3)
        if k3 > 0:
            cx0 = SAFE[0] + bw / 2 * 1.04  # room for the pulse inside the safe zone
            hw, hh = bw / 2 * pulse, 56 * pulse
            col = th["acc"] if theme != "light" else VIOLET
            d.rounded_rectangle((cx0 - hw, y + 56 - hh, cx0 + hw, y + 56 + hh), 56, fill=rgb(col, int(255 * k3)))
            tc = INK if theme != "light" else WHITE
            d.text((cx0 - tw(sc["button"], bf) / 2, y + 28), sc["button"], font=bf, fill=rgb(tc, int(255 * k3)))


SCENES = dict(hook=s_hook, dms=s_dms, phone=s_phone, statement=s_statement, checklist=s_checklist,
              number=s_number, versus=s_versus, cta=s_cta)


def scene_events(sc, start, dur):
    ev = []
    typ = sc["type"]
    if typ == "dms":
        n = len(sc["messages"])
        gap = (dur - 0.4) / (n + 0.5)
        ev += [("pop", start + 0.25 + i * gap) for i in range(n)]
    if typ == "checklist":
        n = len(sc["items"])
        gap = (dur - 0.7) / (n + 0.3)
        ev += [("tick", start + 0.57 + i * gap) for i in range(n)]
    if typ == "phone":
        per = dur / len(sc["screens"])
        ev += [("whoosh", start + i * per) for i in range(1, len(sc["screens"]))]
        if sc.get("tap"):
            ev.append(("tap", start + sc["tap"][2]))
    return ev


def render(spec_path, out_dir):
    spec = json.load(open(spec_path))
    rid = spec["id"]
    theme = spec.get("theme", "light")
    seed = int(spec.get("seed", 1))
    scenes = spec["scenes"]
    os.makedirs(out_dir, exist_ok=True)
    starts, t = [], 0.0
    for sc in scenes:
        starts.append(t)
        t += sc["dur"]
    total = t
    nframes = int(round(total * FPS))
    events = []
    for i, (sc, st) in enumerate(zip(scenes, starts)):
        if i > 0:
            events.append(("whoosh", st - 0.08))
        events += scene_events(sc, st, sc["dur"])
    wav = os.path.join(out_dir, rid + ".wav")
    bpm = music.score(total, seed, events, wav)
    mp4 = os.path.join(out_dir, rid + ".mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", mp4]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    sheet_frames = []
    sample_times = set()
    for st, sc in zip(starts, scenes):
        sample_times.add(int((st + min(sc["dur"] - 0.05, max(0.9, sc["dur"] * 0.7))) * FPS))
    sample_times.add(0)
    cover = None

    def draw_scene(i, lt):
        sc = scenes[i]
        th = sc.get("theme", theme)
        im = background(th, starts[i] + lt, seed)
        SCENES[sc["type"]](im, lt, sc["dur"], sc, th, events)
        caption(im, sc.get("caption"), lt, th)
        return im

    for fi in range(nframes):
        gt = fi / FPS
        i = max(j for j, s in enumerate(starts) if s <= gt + 1e-9)
        lt = gt - starts[i]
        im = draw_scene(i, lt)
        trans = 0.2
        if i > 0 and lt < trans:
            prev = draw_scene(i - 1, scenes[i - 1]["dur"] - 1 / FPS)
            k = ease_io(lt / trans)
            im = Image.blend(prev, im, k)
        frame = im.convert("RGB")
        proc.stdin.write(frame.tobytes())
        if fi in sample_times:
            sheet_frames.append((gt, frame.copy()))
        if fi == 0:
            first = frame.copy()
        if abs(gt - min(1.2, scenes[0]["dur"] - 0.1)) < 0.5 / FPS:
            cover = frame.copy()
    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        raise SystemExit("ffmpeg failed")
    (cover or first).save(os.path.join(out_dir, rid + "_cover.jpg"), quality=90)
    # contact sheet with safe-zone guide
    thumbs = []
    for gt, fr in sheet_frames:
        g = fr.copy()
        gd = ImageDraw.Draw(g)
        gd.rectangle(SAFE, outline=(255, 0, 80), width=4)
        g = g.resize((270, 480))
        ImageDraw.Draw(g).text((8, 8), f"{gt:.1f}s", fill=(255, 0, 80), font=body(26, 800))
        thumbs.append(g)
    cols = min(5, len(thumbs))
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * 280 + 10, rows * 490 + 10), "white")
    for k, th_ in enumerate(thumbs):
        sheet.paste(th_, (10 + (k % cols) * 280, 10 + (k // cols) * 490))
    sheet.save(os.path.join(out_dir, rid + "_sheet.jpg"), quality=85)
    os.remove(wav)
    meta = dict(id=rid, duration=round(total, 2), frames=nframes, bpm=bpm, scenes=len(scenes), events=len(events))
    json.dump(meta, open(os.path.join(out_dir, rid + "_meta.json"), "w"), indent=1)
    print(json.dumps(meta))


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
