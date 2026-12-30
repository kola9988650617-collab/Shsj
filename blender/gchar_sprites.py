"""2x-Supersampled `gchar` Stick-Bean Marvel Character Sprite Generator (PNG with alpha + disk cache).
Used by Blender 4.2 Cycles 3D billboard cards (exact marching_bridge.zip technique) so every
character has crisp #141210 ink outlines, cel-shaded round heads, rubber-hose Bezier limbs,
and casts real ray-traced shadows inside detailed 3D PBR environments.
"""
import hashlib
import math
import os
import numpy as np
from PIL import Image, ImageDraw

INK = (20, 18, 16, 255)
HEAD_LIT = (247, 245, 240, 255)
HEAD_SH = (214, 218, 228, 255)

def _hex(h: str, a: int = 255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def _quad_pts(p0, p1, p2, steps=16):
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        u = 1.0 - t
        pts.append((
            u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
            u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
        ))
    return pts

def _draw_thick_curve(draw: ImageDraw.ImageDraw, pts, width: int, color=INK):
    for a, b in zip(pts, pts[1:]):
        draw.line([a, b], fill=color, width=width)
    r = width * 0.5
    for x, y in pts:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)

def _draw_boot(draw: ImageDraw.ImageDraw, fx, fy, facing=1, rx=28, ry=15, color=INK):
    cx = fx + facing * rx * 0.38
    cy = fy + ry * 0.15
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color)

def _draw_sweat_drop(draw: ImageDraw.ImageDraw, x, y, s=26):
    pts = [
        (x, y - s * 1.15), (x + s * 0.68, y + s * 0.20), (x + s * 0.52, y + s * 0.72),
        (x, y + s * 0.92), (x - s * 0.52, y + s * 0.72), (x - s * 0.68, y + s * 0.20),
    ]
    draw.polygon(pts, fill=_hex("66CEFF"), outline=INK)
    draw.line(pts + [pts[0]], fill=INK, width=max(4, int(s * 0.22)), joint="curve")
    draw.ellipse([x - s * 0.30, y + s * 0.05, x - s * 0.05, y + s * 0.48], fill=(242, 252, 255, 255))

def _draw_star(draw: ImageDraw.ImageDraw, cx, cy, r_out, fill, outline=INK, lw=4):
    pts = []
    r_in = r_out * 0.42
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=fill)
    if lw > 0:
        draw.line(pts + [pts[0]], fill=outline, width=lw, joint="curve")

def _draw_cel_capsule(img: Image.Image, x0, y0, x1, y1, rad, lit_col, sh_col, lw=14, extra_fn=None):
    W, H = img.size
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=lit_col)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=255)
    inside = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    di = ImageDraw.Draw(inside)
    di.rectangle([x0 + (x1 - x0) * 0.67, y0 - 10, x1 + 10, y1 + 10], fill=sh_col)
    if extra_fn is not None:
        extra_fn(di, x0, y0, x1, y1)
    layer.paste(inside, (0, 0), Image.fromarray(np.minimum(np.array(mask), np.array(inside)[:, :, 3])))
    img.alpha_composite(layer)
    ImageDraw.Draw(img).rounded_rectangle([x0, y0, x1, y1], radius=rad, outline=INK, width=lw)

def _draw_cel_head(img: Image.Image, cx, cy, rx, ry, lit_col, sh_col, lw=14):
    W, H = img.size
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=sh_col)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    lit = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ox, oy = -rx * 0.14, -ry * 0.12
    ImageDraw.Draw(lit).ellipse([cx + ox - rx * 0.98, cy + oy - ry * 0.98, cx + ox + rx * 0.98, cy + oy + ry * 0.98], fill=lit_col)
    layer.paste(lit, (0, 0), Image.fromarray(np.minimum(np.array(mask), np.array(lit)[:, :, 3])))
    img.alpha_composite(layer)
    ImageDraw.Draw(img).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=INK, width=lw)

def _draw_gchar_face(draw: ImageDraw.ImageDraw, cx, cy, hr, expr="determined", lid_col=HEAD_LIT, eye_shift=0.0, sweat=False):
    ex_off = hr * 0.28
    ey = cy + hr * 0.02
    el_x = cx - ex_off + eye_shift * 8
    er_x = cx + ex_off + eye_shift * 8
    bw = max(9, int(hr * 0.085))

    if expr == "blank_white":
        for ex in (el_x, er_x):
            draw.ellipse([ex - hr * 0.16, ey - hr * 0.16, ex + hr * 0.16, ey + hr * 0.16], fill=(248, 253, 255, 255), outline=INK, width=8)
        my = cy + hr * 0.36
        draw.line([(cx - hr * 0.16, my), (cx + hr * 0.16, my)], fill=INK, width=bw)
    elif expr == "shock":
        er = hr * 0.22
        for ex in (el_x, er_x):
            draw.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(255, 255, 255, 255), outline=INK, width=9)
            pr = max(7, hr * 0.055)
            draw.ellipse([ex - pr, ey - pr, ex + pr, ey + pr], fill=INK)
        draw.line([(el_x - hr * 0.16, ey - er - hr * 0.06), (el_x + hr * 0.16, ey - er - hr * 0.14)], fill=INK, width=bw)
        draw.line([(er_x - hr * 0.16, ey - er - hr * 0.14), (er_x + hr * 0.16, ey - er - hr * 0.06)], fill=INK, width=bw)
        my = cy + hr * 0.38
        mw, mh = hr * 0.18, hr * 0.20
        draw.ellipse([cx - mw, my - mh, cx + mw, my + mh], fill=_hex("241216"), outline=INK, width=8)
        draw.ellipse([cx - mw * 0.55, my + mh * 0.15, cx + mw * 0.55, my + mh * 0.85], fill=_hex("D84A4E"))
    elif expr in ("lifeless", "closed"):
        for ex in (el_x, er_x):
            _draw_thick_curve(draw, _quad_pts((ex - hr * 0.15, ey), (ex, ey + hr * 0.10), (ex + hr * 0.15, ey), 10), bw, INK)
        my = cy + hr * 0.36
        _draw_thick_curve(draw, _quad_pts((cx - hr * 0.15, my + 6), (cx, my - 6), (cx + hr * 0.15, my + 6), 10), bw, INK)
    elif expr == "smile":
        for ex in (el_x, er_x):
            draw.ellipse([ex - hr * 0.10, ey - hr * 0.14, ex + hr * 0.10, ey + hr * 0.14], fill=INK)
            draw.ellipse([ex - hr * 0.05, ey - hr * 0.09, ex + hr * 0.01, ey - hr * 0.03], fill=(255, 255, 255, 255))
        draw.line([(el_x - hr * 0.14, ey - hr * 0.24), (el_x + hr * 0.14, ey - hr * 0.26)], fill=INK, width=int(bw * 0.85))
        draw.line([(er_x - hr * 0.14, ey - hr * 0.26), (er_x + hr * 0.14, ey - hr * 0.24)], fill=INK, width=int(bw * 0.85))
        my = cy + hr * 0.30
        _draw_thick_curve(draw, _quad_pts((cx - hr * 0.22, my), (cx, my + hr * 0.22), (cx + hr * 0.22, my), 12), bw, INK)
    elif expr == "smirk":
        for ex in (el_x, er_x):
            draw.ellipse([ex - hr * 0.10, ey - hr * 0.13, ex + hr * 0.10, ey + hr * 0.13], fill=INK)
            draw.rectangle([ex - hr * 0.14, ey - hr * 0.16, ex + hr * 0.14, ey - hr * 0.02], fill=lid_col)
            draw.line([(ex - hr * 0.14, ey - hr * 0.02), (ex + hr * 0.14, ey - hr * 0.02)], fill=INK, width=bw)
        draw.line([(el_x - hr * 0.15, ey - hr * 0.22), (el_x + hr * 0.15, ey - hr * 0.16)], fill=INK, width=bw)
        draw.line([(er_x - hr * 0.15, ey - hr * 0.25), (er_x + hr * 0.15, ey - hr * 0.22)], fill=INK, width=bw)
        my = cy + hr * 0.35
        _draw_thick_curve(draw, _quad_pts((cx - hr * 0.16, my + 2), (cx + hr * 0.05, my + 6), (cx + hr * 0.24, my - 14), 10), bw, INK)
    elif expr in ("worried", "conflicted"):
        for ex in (el_x, er_x):
            draw.ellipse([ex - hr * 0.10, ey - hr * 0.14, ex + hr * 0.10, ey + hr * 0.14], fill=INK)
            draw.ellipse([ex - hr * 0.05, ey - hr * 0.08, ex + hr * 0.01, ey - hr * 0.02], fill=(255, 255, 255, 255))
        draw.line([(el_x - hr * 0.16, ey - hr * 0.18), (el_x + hr * 0.16, ey - hr * 0.28)], fill=INK, width=bw)
        draw.line([(er_x - hr * 0.16, ey - hr * 0.28), (er_x + hr * 0.16, ey - hr * 0.18)], fill=INK, width=bw)
        my = cy + hr * 0.37
        _draw_thick_curve(draw, _quad_pts((cx - hr * 0.17, my + 8), (cx, my - 10), (cx + hr * 0.17, my + 8), 10), bw, INK)
    elif expr == "snarl":
        for ex in (el_x, er_x):
            draw.ellipse([ex - hr * 0.10, ey - hr * 0.14, ex + hr * 0.10, ey + hr * 0.14], fill=INK)
        draw.line([(el_x - hr * 0.18, ey - hr * 0.28), (el_x + hr * 0.18, ey - hr * 0.12)], fill=INK, width=int(bw * 1.15))
        draw.line([(er_x - hr * 0.18, ey - hr * 0.12), (er_x + hr * 0.18, ey - hr * 0.28)], fill=INK, width=int(bw * 1.15))
        my = cy + hr * 0.36
        draw.rounded_rectangle([cx - hr * 0.23, my - hr * 0.10, cx + hr * 0.23, my + hr * 0.10], radius=12, fill=(255, 255, 255, 255), outline=INK, width=8)
        draw.line([(cx - hr * 0.21, my), (cx + hr * 0.21, my)], fill=INK, width=6)
    elif expr == "calm":
        for ex in (el_x, er_x):
            draw.ellipse([ex - hr * 0.095, ey - hr * 0.135, ex + hr * 0.095, ey + hr * 0.135], fill=INK)
            draw.ellipse([ex - hr * 0.04, ey - hr * 0.08, ex + hr * 0.01, ey - hr * 0.03], fill=(255, 255, 255, 255))
        my = cy + hr * 0.35
        _draw_thick_curve(draw, _quad_pts((cx - hr * 0.16, my), (cx, my + 8), (cx + hr * 0.16, my), 10), bw, INK)
    else:
        for ex in (el_x, er_x):
            draw.ellipse([ex - hr * 0.10, ey - hr * 0.14, ex + hr * 0.10, ey + hr * 0.14], fill=INK)
            draw.ellipse([ex - hr * 0.04, ey - hr * 0.08, ex + hr * 0.01, ey - hr * 0.03], fill=(255, 255, 255, 255))
        ang_drop = 0.14 if expr == "frown" else 0.18
        draw.line([(el_x - hr * 0.17, ey - hr * 0.27), (el_x + hr * 0.17, ey - hr * ang_drop)], fill=INK, width=bw)
        draw.line([(er_x - hr * 0.17, ey - hr * ang_drop), (er_x + hr * 0.17, ey - hr * 0.27)], fill=INK, width=bw)
        my = cy + hr * 0.36
        if expr == "frown":
            _draw_thick_curve(draw, _quad_pts((cx - hr * 0.17, my + 8), (cx, my - 8), (cx + hr * 0.17, my + 8), 10), bw, INK)
        else:
            draw.line([(cx - hr * 0.16, my), (cx + hr * 0.16, my)], fill=INK, width=bw)

    if sweat:
        _draw_sweat_drop(draw, cx + hr * 0.78, cy - hr * 0.34, hr * 0.22)

def _draw_hair_cap(draw: ImageDraw.ImageDraw, cx, cy, hr, color, style="swoop", silver_temples=False):
    if style == "swoop":
        pts = [
            (cx - hr * 0.96, cy - hr * 0.10), (cx - hr * 0.80, cy - hr * 0.90), (cx - hr * 0.10, cy - hr * 1.16),
            (cx + hr * 0.62, cy - hr * 1.02), (cx + hr * 1.00, cy - hr * 0.42), (cx + hr * 0.92, cy - hr * 0.04),
            (cx + hr * 0.56, cy - hr * 0.42), (cx + hr * 0.04, cy - hr * 0.56), (cx - hr * 0.54, cy - hr * 0.42),
        ]
    elif style == "short":
        pts = [
            (cx - hr * 0.92, cy - hr * 0.18), (cx - hr * 0.78, cy - hr * 0.86), (cx, cy - hr * 1.08),
            (cx + hr * 0.78, cy - hr * 0.86), (cx + hr * 0.92, cy - hr * 0.18), (cx + hr * 0.55, cy - hr * 0.48),
            (cx, cy - hr * 0.56), (cx - hr * 0.55, cy - hr * 0.48),
        ]
    elif style == "curls":
        pts = [
            (cx - hr * 0.94, cy - hr * 0.22), (cx - hr * 0.66, cy - hr * 1.04), (cx - hr * 0.22, cy - hr * 0.86),
            (cx + hr * 0.08, cy - hr * 1.14), (cx + hr * 0.44, cy - hr * 0.88), (cx + hr * 0.86, cy - hr * 0.96),
            (cx + hr * 0.94, cy - hr * 0.22), (cx, cy - hr * 0.58),
        ]
    else:
        pts = [
            (cx - hr * 0.98, cy + hr * 0.12), (cx - hr * 0.82, cy - hr * 0.92), (cx, cy - hr * 1.12),
            (cx + hr * 0.82, cy - hr * 0.92), (cx + hr * 0.98, cy + hr * 0.12), (cx + hr * 0.56, cy - hr * 0.42),
            (cx, cy - hr * 0.52), (cx - hr * 0.56, cy - hr * 0.42),
        ]
    draw.polygon(pts, fill=color)
    draw.line(pts + [pts[0]], fill=INK, width=12, joint="curve")
    if silver_temples:
        for sx in (-1, 1):
            tx = cx + sx * hr * 0.82
            draw.rounded_rectangle([tx - 12, cy - hr * 0.34, tx + 12, cy - hr * 0.04], radius=6, fill=_hex("E2E8F0"), outline=INK, width=5)

def _draw_shield(draw: ImageDraw.ImageDraw, cx, cy, r=82):
    for rad, col, lw in [(r, _hex("D02A2A"), 11), (r * 0.76, _hex("F7F5F0"), 7), (r * 0.54, _hex("D02A2A"), 7), (r * 0.34, _hex("20458C"), 6)]:
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col, outline=INK, width=lw)
    _draw_star(draw, cx, cy, r * 0.25, (255, 255, 255, 255), INK, lw=3)

def _draw_stormbreaker(draw: ImageDraw.ImageDraw, hx, hy, angle_deg=-20):
    rad = math.radians(angle_deg)
    dx, dy = math.sin(rad), -math.cos(rad)
    px, py = -dy, dx
    p0 = (hx - dx * 75, hy - dy * 75)
    p1 = (hx + dx * 155, hy + dy * 155)
    draw.line([p0, p1], fill=INK, width=24)
    draw.line([p0, p1], fill=_hex("6E4626"), width=13)
    ax, ay = hx + dx * 138, hy + dy * 138
    blade = [
        (ax - px * 58 + dx * 28, ay - py * 58 + dy * 28), (ax + px * 68 + dx * 38, ay + py * 68 + dy * 38),
        (ax + px * 78 - dx * 36, ay + py * 78 - dy * 36), (ax - px * 58 - dx * 24, ay - py * 58 - dy * 24),
    ]
    draw.polygon(blade, fill=_hex("94A3B8"))
    draw.line(blade + [blade[0]], fill=INK, width=10, joint="curve")

def render_gchar_png(
    cache_dir: str,
    hero: str,
    expr: str = "determined",
    leg_mode: str = "idle",
    leg_phase: float = 0.0,
    arm_l_ang: float = -22.0,
    arm_l_bend: float = 28.0,
    arm_r_ang: float = 22.0,
    arm_r_bend: float = -28.0,
    head_tilt: float = 0.0,
    eye_shift: float = 0.0,
    sweat: bool = False,
    shield: bool = False,
    briefcase: bool = False,
    wrist_gps: bool = False,
    wing_spread: float = 0.0,
    stormbreaker: bool = False,
    loki_heart_lit: bool = True,
    ghost_col=None,
) -> str:
    """Renders (or returns cached) 768x992 anti-aliased RGBA PNG of a gchar character.
    Quantizes continuous angles slightly so Blender Cycles reuses cached PNGs across frames!
    """
    os.makedirs(cache_dir, exist_ok=True)
    sig = (
        hero, expr, leg_mode,
        round(leg_phase, 1), round(arm_l_ang / 3.0), round(arm_l_bend / 3.0),
        round(arm_r_ang / 3.0), round(arm_r_bend / 3.0), round(head_tilt / 1.5),
        round(eye_shift, 1), bool(sweat), bool(shield), bool(briefcase),
        bool(wrist_gps), round(wing_spread, 1), bool(stormbreaker),
        bool(loki_heart_lit), tuple(ghost_col) if ghost_col else None,
    )
    hkey = hashlib.md5(repr(sig).encode("utf-8")).hexdigest()[:16]
    out_path = os.path.join(cache_dir, f"{hero}_{hkey}.png")
    if os.path.isfile(out_path):
        return out_path

    W, H = 960, 1240
    cx = W // 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    is_doom = hero in ("doom", "god_doom")
    is_hulk = hero == "hulk"
    is_kid = hero == "son"
    torso_w = 276 if (is_doom or is_hulk) else 224
    torso_h = 330 if (is_doom or is_hulk) else 310
    hr = 166 if not is_kid else 148
    limb_w = 28 if (is_doom or is_hulk) else 22

    # Feet touch bottom cleanly around y=1188 so plane bottom aligns directly with 3D floor z=0!
    foot_y = 1185
    hip_y = 895 if leg_mode != "kneel" else 975
    torso_y1 = hip_y + 24
    torso_y0 = torso_y1 - torso_h
    head_cy = torso_y0 - hr * 0.80

    # Back layers: Falcon wings & Capes
    if hero == "sam":
        sp = max(0.15, min(1.0, wing_spread))
        for s in (-1, 1):
            w_pts = [
                (cx + s * 45, torso_y0 + 75), (cx + s * (160 + 250 * sp), torso_y0 - 30 - 95 * sp),
                (cx + s * (190 + 270 * sp), torso_y0 + 135 - 30 * sp), (cx + s * (120 + 140 * sp), torso_y0 + 205),
                (cx + s * 45, torso_y0 + 185),
            ]
            d.polygon(w_pts, fill=_hex("94A3B8"))
            stripe = [
                (cx + s * 65, torso_y0 + 72), (cx + s * (155 + 240 * sp), torso_y0 - 20 - 88 * sp),
                (cx + s * (165 + 245 * sp), torso_y0 + 18 - 72 * sp), (cx + s * 65, torso_y0 + 106),
            ]
            d.polygon(stripe, fill=_hex("DC2626"))
            d.line(w_pts + [w_pts[0]], fill=INK, width=12, joint="curve")

    cape_colors = {"doom": _hex("14532D"), "god_doom": _hex("F1F5F9"), "loki": _hex("114D2A"), "thor": _hex("B91C1C")}
    if hero in cape_colors:
        cw_top, cw_bot = torso_w * 0.62, torso_w * 0.92
        cape = [(cx - cw_top, torso_y0 + 18), (cx + cw_top, torso_y0 + 18), (cx + cw_bot, torso_y1 + 145), (cx, torso_y1 + 185), (cx - cw_bot, torso_y1 + 145)]
        d.polygon(cape, fill=cape_colors[hero])
        d.line(cape + [cape[0]], fill=INK, width=14, joint="curve")

    # Rubber-hose legs + oval boots
    hip_sp = 66 if (is_doom or is_hulk) else 52
    if leg_mode == "kneel":
        l_pts = _quad_pts((cx - hip_sp, hip_y), (cx - hip_sp - 95, hip_y + 90), (cx - hip_sp + 15, foot_y - 18))
        r_pts = _quad_pts((cx + hip_sp, hip_y), (cx + hip_sp + 105, hip_y + 135), (cx + hip_sp - 10, foot_y - 18))
        _draw_thick_curve(d, l_pts, limb_w, INK); _draw_thick_curve(d, r_pts, limb_w, INK)
        _draw_boot(d, l_pts[-1][0], l_pts[-1][1], -1); _draw_boot(d, r_pts[-1][0], r_pts[-1][1], 1)
    elif leg_mode == "float":
        l_ft = (cx - hip_sp - 28, foot_y - 60); r_ft = (cx + hip_sp + 22, foot_y - 25)
        _draw_thick_curve(d, _quad_pts((cx - hip_sp, hip_y), (cx - hip_sp - 48, hip_y + 120), l_ft), limb_w, INK)
        _draw_thick_curve(d, _quad_pts((cx + hip_sp, hip_y), (cx + hip_sp + 36, hip_y + 135), r_ft), limb_w, INK)
        _draw_boot(d, l_ft[0], l_ft[1], -1); _draw_boot(d, r_ft[0], r_ft[1], 1)
    else:
        spread = 18 if leg_mode == "idle" else 34
        l_ft = (cx - hip_sp - spread, foot_y); r_ft = (cx + hip_sp + spread, foot_y)
        _draw_thick_curve(d, _quad_pts((cx - hip_sp, hip_y), (cx - hip_sp - spread - 12, (hip_y + foot_y) * 0.5), l_ft), limb_w, INK)
        _draw_thick_curve(d, _quad_pts((cx + hip_sp, hip_y), (cx + hip_sp + spread + 12, (hip_y + foot_y) * 0.5), r_ft), limb_w, INK)
        _draw_boot(d, l_ft[0], l_ft[1], -1); _draw_boot(d, r_ft[0], r_ft[1], 1)

    # Capsule torso with Marvel costume detailing
    tx0, ty0, tx1, ty1 = cx - torso_w // 2, torso_y0, cx + torso_w // 2, torso_y1
    rad = int(torso_w * 0.44)

    if hero == "steve":
        def steve_ex(di, x0, y0, x1, y1):
            for k in range(5):
                sx = x0 + 20 + k * ((x1 - x0 - 40) / 5.0)
                di.rectangle([sx, y0 + 160, sx + (x1 - x0 - 40) / 5.0 + 2, y1 - 45], fill=_hex("D02A2A") if k % 2 == 0 else _hex("F7F5F0"))
            di.rectangle([x0 + 40, y0, x0 + 62, y0 + 190], fill=_hex("5C381E"), outline=INK, width=6)
            di.rectangle([x1 - 62, y0, x1 - 40, y0 + 190], fill=_hex("5C381E"), outline=INK, width=6)
            di.rectangle([x0 - 10, y0 + 210, x1 + 10, y0 + 248], fill=_hex("5C381E"), outline=INK, width=8)
            di.rounded_rectangle([cx - 26, y0 + 206, cx + 26, y0 + 252], radius=8, fill=_hex("E8B93A"), outline=INK, width=6)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("24498A"), _hex("173163"), 14, steve_ex)
        _draw_star(ImageDraw.Draw(img), cx, ty0 + 96, 46, (250, 250, 248, 255), INK, 6)
    elif hero == "sam":
        def sam_ex(di, x0, y0, x1, y1):
            di.polygon([(x0 + 18, y0 + 10), (cx, y0 + 160), (x1 - 18, y0 + 10), (x1 - 48, y0 + 10), (cx, y0 + 112), (x0 + 48, y0 + 10)], fill=_hex("DC2626"), outline=INK)
            di.rectangle([x0 - 10, y0 + 210, x1 + 10, y0 + 246], fill=_hex("242A34"), outline=INK, width=8)
            di.rounded_rectangle([cx - 24, y0 + 206, cx + 24, y0 + 250], radius=6, fill=_hex("CBD5E1"), outline=INK, width=6)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("64748B"), _hex("475569"), 14, sam_ex)
    elif hero == "walker":
        def w_ex(di, x0, y0, x1, y1):
            di.rectangle([x0 + 30, y0 + 150, x1 - 30, y0 + 210], fill=_hex("B91C1C"))
            di.rectangle([x0 - 10, y0 + 210, x1 + 10, y0 + 244], fill=_hex("1E293B"), outline=INK, width=8)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("1E293B"), _hex("0F172A"), 14, w_ex)
    elif hero == "victor":
        def v_ex(di, x0, y0, x1, y1):
            di.line([(x0 + 32, y0 + 10), (cx, y0 + 125), (x1 - 32, y0 + 10)], fill=_hex("EAB308"), width=12)
            di.rectangle([x0 - 10, y0 + 208, x1 + 10, y0 + 246], fill=_hex("5C381E"), outline=INK, width=8)
            di.rounded_rectangle([cx - 28, y0 + 204, cx + 28, y0 + 250], radius=8, fill=_hex("EAB308"), outline=INK, width=6)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("15803D"), _hex("115E2D"), 14, v_ex)
    elif hero in ("doom", "god_doom"):
        is_god = hero == "god_doom"
        main_l, main_s = (_hex("F8FAFC"), _hex("CBD5E1")) if is_god else (_hex("15803D"), _hex("115E2D"))
        plate_l, plate_s = (_hex("E2E8F0"), _hex("94A3B8")) if is_god else (_hex("94A3B8"), _hex("64748B"))
        def d_ex(di, x0, y0, x1, y1):
            di.rounded_rectangle([x0 + 24, y0 + 18, x1 - 24, y0 + 175], radius=32, fill=plate_l, outline=INK, width=10)
            di.rectangle([x0 + (x1 - x0) * 0.65, y0 + 24, x1 - 28, y0 + 170], fill=plate_s)
            di.rectangle([x0 - 10, y0 + 205, x1 + 10, y0 + 248], fill=_hex("EAB308") if is_god else _hex("5C381E"), outline=INK, width=8)
            di.rounded_rectangle([cx - 32, y0 + 200, cx + 32, y0 + 252], radius=8, fill=_hex("F2C63E"), outline=INK, width=7)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, main_l, main_s, 14, d_ex)
        for gx in (cx - 86, cx + 86):
            ImageDraw.Draw(img).ellipse([gx - 22, ty0 + 38, gx + 22, ty0 + 82], fill=_hex("F4CA44"), outline=INK, width=8)
    elif hero == "loki":
        def l_ex(di, x0, y0, x1, y1):
            di.line([(x0 + 24, y0 + 12), (cx, y0 + 135), (x1 - 24, y0 + 12)], fill=_hex("EAB308"), width=13)
            di.rectangle([x0 - 10, y0 + 208, x1 + 10, y0 + 244], fill=_hex("EAB308"), outline=INK, width=8)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("166534"), _hex("0E4423"), 14, l_ex)
        ImageDraw.Draw(img).ellipse([cx - 32, ty0 + 104, cx + 32, ty0 + 168], fill=_hex("4ADE80") if loki_heart_lit else _hex("14241C"), outline=_hex("F2C63E"), width=9)
    elif hero == "reed":
        def r_ex(di, x0, y0, x1, y1):
            di.rectangle([x0 - 10, y0, x1 + 10, y0 + 68], fill=_hex("F2F5FA"), outline=INK, width=8)
            di.rectangle([x0 - 10, y0 + 210, x1 + 10, y0 + 244], fill=_hex("1E293B"), outline=INK, width=8)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("1D63CC"), _hex("134799"), 14, r_ex)
        ImageDraw.Draw(img).ellipse([cx - 36, ty0 + 88, cx + 36, ty0 + 160], fill=_hex("F8FAFC"), outline=INK, width=8)
        ImageDraw.Draw(img).ellipse([cx - 18, ty0 + 106, cx + 18, ty0 + 142], fill=_hex("1D63CC"))
    elif hero == "thor":
        def t_ex(di, x0, y0, x1, y1):
            for sx in (-1, 1):
                for dy in (62, 118, 174):
                    di.ellipse([cx + sx * 44 - 18, y0 + dy - 18, cx + sx * 44 + 18, y0 + dy + 18], fill=_hex("94A3B8"), outline=INK, width=6)
            di.rectangle([x0 - 10, y0 + 212, x1 + 10, y0 + 246], fill=_hex("475569"), outline=INK, width=8)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("1E293B"), _hex("0F172A"), 14, t_ex)
    elif hero == "hulk":
        def h_ex(di, x0, y0, x1, y1):
            di.rectangle([x0 - 10, y0 + 200, x1 + 10, y1 + 10], fill=_hex("6B21A8"), outline=INK, width=10)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("4CAF50"), _hex("358438"), 14, h_ex)
    elif hero == "spidey":
        def sp_ex(di, x0, y0, x1, y1):
            di.polygon([(x0, y0), (x1, y0), (x1 - 24, y0 + 175), (cx, y0 + 240), (x0 + 24, y0 + 175)], fill=_hex("DC2626"), outline=INK)
            di.ellipse([cx - 18, y0 + 96, cx + 18, y0 + 144], fill=INK)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("1D4ED8"), _hex("1E3A8A"), 14, sp_ex)
    elif hero == "kang":
        def k_ex(di, x0, y0, x1, y1):
            di.rectangle([x0 - 10, y0, x1 + 10, y0 + 75], fill=_hex("15803D"), outline=INK, width=8)
            di.rectangle([x0 - 10, y0 + 205, x1 + 10, y0 + 245], fill=_hex("15803D"), outline=INK, width=8)
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, _hex("6B21A8"), _hex("4C1D95"), 14, k_ex)
    else:
        pals = {"peggy": (_hex("C42838"), _hex("941B28")), "wife": (_hex("C97A4A"), _hex("9C5730")), "son": (_hex("2D8A7E"), _hex("1E635A"))}
        c_l, c_s = pals.get(hero, (_hex("3B82F6"), _hex("1D4ED8")))
        _draw_cel_capsule(img, tx0, ty0, tx1, ty1, rad, c_l, c_s, 14)

    # Articulated rubber-hose arms & props
    d = ImageDraw.Draw(img)
    sh_y = torso_y0 + 72
    sh_x = torso_w * 0.44
    u_len = 135 if not is_kid else 108
    f_len = 128 if not is_kid else 102

    def draw_arm(side, ang_deg, bend_deg):
        sx = cx + side * sh_x
        r1 = math.radians(ang_deg)
        ex, ey = sx + math.sin(r1) * u_len, sh_y + math.cos(r1) * u_len
        r2 = math.radians(ang_deg + bend_deg)
        hx, hy = ex + math.sin(r2) * f_len, ey + math.cos(r2) * f_len
        _draw_thick_curve(d, _quad_pts((sx, sh_y), (ex, ey), (hx, hy)), limb_w, INK)
        return hx, hy, ex, ey

    lhx, lhy, lex, ley = draw_arm(-1, arm_l_ang, arm_l_bend)
    rhx, rhy, rex, rey = draw_arm(1, arm_r_ang, arm_r_bend)

    if briefcase:
        d.rounded_rectangle([lhx - 52, lhy - 8, lhx + 52, lhy + 66], radius=12, fill=_hex("CBD5E1"), outline=INK, width=9)
        d.rectangle([lhx - 16, lhy - 22, lhx + 16, lhy - 6], outline=INK, width=7)
    if shield:
        _draw_shield(d, lhx, lhy, r=86)
    if wrist_gps:
        mx, my = (rex + rhx) * 0.52, (rey + rhy) * 0.52
        d.ellipse([mx - 36, my - 36, mx + 36, my + 36], fill=(72, 238, 255, 115))
        d.rounded_rectangle([mx - 18, my - 14, mx + 18, my + 14], radius=7, fill=_hex("4CEEFF"), outline=INK, width=6)
    if stormbreaker:
        _draw_stormbreaker(d, rhx, rhy, angle_deg=-22)

    # Big iconic gchar head
    head_canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dh = ImageDraw.Draw(head_canvas)

    if hero in ("doom", "god_doom"):
        hood_c = _hex("F8FAFC") if hero == "god_doom" else _hex("15803D")
        hood_pts = [(cx - hr * 1.18, head_cy + hr * 0.42), (cx - hr * 1.16, head_cy - hr * 0.72), (cx, head_cy - hr * 1.32),
                    (cx + hr * 1.16, head_cy - hr * 0.72), (cx + hr * 1.18, head_cy + hr * 0.42), (cx, head_cy + hr * 1.02)]
        dh.polygon(hood_pts, fill=hood_c)
        dh.line(hood_pts + [hood_pts[0]], fill=INK, width=15, joint="curve")
        dh.ellipse([cx - hr * 0.90, head_cy - hr * 0.88, cx + hr * 0.90, head_cy + hr * 0.92], fill=_hex("0B1812"))
        _draw_cel_head(head_canvas, cx, head_cy + 8, hr * 0.78, hr * 0.82, _hex("ADBACE"), _hex("7B8A9E"), 13)
        dh = ImageDraw.Draw(head_canvas)
        dh.line([(cx - hr * 0.64, head_cy - hr * 0.24), (cx, head_cy - hr * 0.12), (cx + hr * 0.64, head_cy - hr * 0.24)], fill=INK, width=11)
        dh.rounded_rectangle([cx - 64, head_cy + 48, cx + 64, head_cy + 112], radius=14, fill=_hex("334155"), outline=INK, width=9)
        for i in range(4):
            gx = cx - 42 + i * 28
            dh.line([(gx, head_cy + 56), (gx, head_cy + 104)], fill=INK, width=8)
        eye_fill = _hex("35FF88") if expr != "dead" else _hex("0A0D12")
        for s in (-1, 1):
            epts = [(cx + s * 22, head_cy + 12), (cx + s * 92, head_cy - 14), (cx + s * 86, head_cy + 20), (cx + s * 26, head_cy + 28)]
            dh.polygon(epts, fill=eye_fill)
            dh.line(epts + [epts[0]], fill=INK, width=8, joint="curve")
    elif hero == "spidey":
        _draw_cel_head(head_canvas, cx, head_cy, hr, hr * 0.96, _hex("DC2626"), _hex("A31820"), 14)
        dh = ImageDraw.Draw(head_canvas)
        for s in (-1, 1):
            lpts = [(cx + s * 18, head_cy + 24), (cx + s * 56, head_cy - 54), (cx + s * 124, head_cy - 34), (cx + s * 102, head_cy + 40)]
            dh.polygon(lpts, fill=(255, 255, 255, 255))
            dh.line(lpts + [lpts[0]], fill=INK, width=13, joint="curve")
    elif hero == "kang":
        _draw_cel_head(head_canvas, cx, head_cy, hr * 1.04, hr * 1.02, _hex("6B21A8"), _hex("4C1D95"), 14)
        _draw_cel_head(head_canvas, cx, head_cy + 6, hr * 0.78, hr * 0.80, _hex("3B82F6"), _hex("1D4ED8"), 10)
        dh = ImageDraw.Draw(head_canvas)
        for s in (-1, 1):
            dh.ellipse([cx + s * 46 - 24, head_cy - 12, cx + s * 46 + 24, head_cy + 24], fill=_hex("7CEEFF"), outline=INK, width=7)
    else:
        if hero in ("loki", "peggy", "wife"):
            h_back = {"loki": _hex("1C1C24"), "peggy": _hex("54301E"), "wife": _hex("8E3422")}[hero]
            dh.rounded_rectangle([cx - hr * 1.06, head_cy - hr * 0.55, cx + hr * 1.06, head_cy + hr * 1.25], radius=90, fill=h_back, outline=INK, width=13)
        skin_lit, skin_sh = HEAD_LIT, HEAD_SH
        if hero == "hulk": skin_lit, skin_sh = _hex("58B95C"), _hex("3D8C40")
        elif hero == "loki" and expr == "lifeless": skin_lit, skin_sh = _hex("D2DCD6"), _hex("A4B3AC")
        elif hero == "sam": skin_lit, skin_sh = _hex("E6D5C6"), _hex("C6B09E")
        _draw_cel_head(head_canvas, cx, head_cy, hr, hr * 0.96, skin_lit, skin_sh, 14)
        dh = ImageDraw.Draw(head_canvas)
        _draw_gchar_face(dh, cx, head_cy, hr, expr=expr, lid_col=skin_lit, eye_shift=eye_shift, sweat=sweat)
        if hero == "sam":
            for s in (-1, 1):
                gx, gy = cx + s * hr * 0.30, head_cy + hr * 0.02
                dh.rounded_rectangle([gx - 42, gy - 28, gx + 42, gy + 28], radius=16, fill=_hex("EF4444"), outline=INK, width=9)
                dh.line([(gx - 24, gy - 12), (gx + 10, gy - 12)], fill=(255, 220, 220, 220), width=6)
            dh.rectangle([cx - 16, head_cy - 6, cx + 16, head_cy + 10], fill=INK)
        hair_map = {
            "steve": (_hex("E5BF5E"), "swoop", False), "sam": (_hex("1E1E24"), "short", False),
            "walker": (_hex("D8B454"), "short", False), "victor": (_hex("5C3620"), "swoop", False),
            "loki": (_hex("1A1A22"), "bob", False), "reed": (_hex("54321E"), "swoop", True),
            "thor": (_hex("E5BF5E"), "swoop", False), "hulk": (_hex("1A1A22"), "curls", False),
            "peggy": (_hex("5A3420"), "bob", False), "wife": (_hex("9A3824"), "bob", False),
            "son": (_hex("5A3420"), "curls", False),
        }
        if hero in hair_map:
            hc, hst, silv = hair_map[hero]
            _draw_hair_cap(dh, cx, head_cy, hr, hc, style=hst, silver_temples=silv)
        if hero == "loki":
            dh.rounded_rectangle([cx - 95, head_cy - hr * 0.80, cx + 95, head_cy - hr * 0.56], radius=12, fill=_hex("F2C63E"), outline=INK, width=9)
            for s in (-1, 1):
                horn = [(cx + s * 44, head_cy - hr * 0.72), (cx + s * 124, head_cy - hr * 1.10), (cx + s * 102, head_cy - hr * 1.78),
                        (cx + s * 78, head_cy - hr * 1.18), (cx + s * 18, head_cy - hr * 0.72)]
                dh.polygon(horn, fill=_hex("F2C63E"))
                dh.line(horn + [horn[0]], fill=INK, width=10, joint="curve")

    if abs(head_tilt) > 0.2:
        head_canvas = head_canvas.rotate(-head_tilt, resample=Image.Resampling.BICUBIC, center=(cx, head_cy + hr * 0.6))
    img.alpha_composite(head_canvas)

    if ghost_col is not None:
        arr = np.array(img)
        g = np.array(ghost_col, dtype=np.float32).reshape(1, 1, 3)
        arr[:, :, :3] = np.clip(arr[:, :, :3].astype(np.float32) * 0.45 + g * 0.55, 0, 255).astype(np.uint8)
        arr[:, :, 3] = (arr[:, :, 3].astype(np.float32) * 0.72).astype(np.uint8)
        img = Image.fromarray(arr, mode="RGBA")

    # Save crisp 768x992 anti-aliased sprite PNG!
    out_im = img.resize((768, 992), Image.Resampling.LANCZOS)
    out_im.save(out_path, "PNG")
    return out_path
