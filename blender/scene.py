"""Master 20-Shot (25-Beat) Cinema 3D Director:
   'What If Captain America Never Went Back to Peggy?'
- Exact `gchar` stick-bean characters rendered as 2x-supersampled 3D billboard cards casting real Cycles shadows
- 7 ultra-dense, razor-sharp 3D PBR movie sets (ZERO blurry DoF, ZERO empty backgrounds!)
- Dynamic 3D camera choreography (14-24 deg orbital arcs, crane sweeps, low-angle tilt-ups, punch-ins, whip-tilts)
- 14-mood studio lighting + procedural gradient HDRI + practical scene lights
- Strictly ZERO captions and ZERO on-screen text overlays
"""
import argparse
import json
import math
import os
import random
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import bpy
from mathutils import Vector

from world_core import (
    lin,
    ball,
    box,
    GcharCard3D,
    build_studio_light_rig,
    apply_mood,
)
from sets_3d import (
    ZONE_1949,
    ZONE_DECK,
    ZONE_WARROOM,
    ZONE_COSMOS,
    ZONE_LATVERIA,
    ZONE_LAB,
    ZONE_THRONE,
    build_shared_mats,
    build_zone_1949,
    build_zone_deck,
    build_zone_warroom,
    build_zone_cosmos,
    build_zone_latveria,
    build_zone_lab,
    build_zone_throne,
)

def clamp01(v):
    return max(0.0, min(1.0, v))

def ease_out(v):
    c = clamp01(v)
    return 1.0 - (1.0 - c) ** 3

def lerp(a, b, t):
    return a + (b - a) * t

def lerp3(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))

def arc_pos(cx, cy, rad0, rad1, a0, a1, z0, z1, p):
    """Smooth 3D orbital camera arc around (cx, cy) while simultaneously dollying & craning!"""
    a = lerp(a0, a1, p)
    r = lerp(rad0, rad1, p)
    return (cx + math.sin(a) * r, cy - math.cos(a) * r, lerp(z0, z1, p))

def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=30)
    ap.add_argument("--frames", type=str, default="")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--res", type=int, default=1080)
    ap.add_argument("--sync", type=str, default="data/sync.json")
    ap.add_argument("--out", type=str, default="frames")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    return ap.parse_args(argv)

def main():
    A = parse_args()
    with open(A.sync, "r", encoding="utf-8") as f:
        sync = json.load(f)

    fps = int(sync.get("fps", 30))
    total_dur = float(sync.get("durationSeconds", 74.6))
    s = sync["shots"]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    M = build_shared_mats()
    lights = build_studio_light_rig()

    # Build all 7 ultra-dense 3D PBR movie environments
    z1949     = build_zone_1949(M)
    zdeck     = build_zone_deck(M)
    zwar      = build_zone_warroom(M)
    zcosmos   = build_zone_cosmos(M)
    zlatveria = build_zone_latveria(M)
    zlab      = build_zone_lab(M)
    zthrone   = build_zone_throne(M)

    # Pool of 6 reusable crisp 3D gchar billboard cards (zero wasted memory, real Cycles shadows!)
    cache_dir = "/tmp/gchar_cache"
    cards = [GcharCard3D(f"slot{i}", height=2.45, cache_dir=cache_dir) for i in range(6)]

    # 75 Drifting Glowing Atmospheric Dust Motes parented to lights["rig"]
    rng = random.Random(101)
    proto = ball((0, 0, -40), (1, 1, 1), M["chalk_white"], None, seg=6)
    dust = []
    for _ in range(75):
        d = proto.copy()
        S.collection.objects.link(d)
        x = rng.uniform(-5.5, 5.5)
        y = rng.uniform(-3.0, 10.5)
        z = rng.uniform(0.2, 6.2)
        sc = rng.uniform(0.012, 0.026)
        d.location = (x, y, z)
        d.scale = (sc, sc, sc)
        d.parent = lights["rig"]
        dust.append((d, x, y, z, rng.uniform(0.25, 0.55)))

    # Cinema Camera — STRICTLY ZERO DoF BLUR so every 3D background stays razor-sharp!
    cam_d = bpy.data.cameras.new("CinemaCam")
    cam_d.lens = 48.0
    cam_d.clip_end = 220.0
    cam_d.dof.use_dof = False
    C = bpy.data.objects.new("CinemaCam", cam_d)
    S.collection.objects.link(C)
    S.camera = C

    # Brief camera-attached full-frame transition flash veil (Quantum flash / Explosion flash)
    flash_ob = box((0, 0, -1.0), (3.0, 3.0, 0.02), M["white_wave"], 0.0, C)
    flash_ob.hide_render = flash_ob.hide_viewport = True

    def set_cam(ox, pos_local, tgt_local, lens_mm=48.0, roll=0.0, shake=0.0, t_now=0.0):
        drift_x = math.sin(t_now * 1.9) * 0.025
        drift_z = math.cos(t_now * 2.3) * 0.020
        sx = (math.sin(t_now * 95.0) * shake if shake > 0 else 0.0) + drift_x
        sz = (math.cos(t_now * 83.0) * shake if shake > 0 else 0.0) + drift_z
        p_w = Vector((ox + pos_local[0] + sx, pos_local[1], pos_local[2] + sz))
        t_w = Vector((ox + tgt_local[0], tgt_local[1], tgt_local[2]))
        cam_d.lens = lens_mm
        C.location = p_w
        rot = (t_w - p_w).to_track_quat("-Z", "Y").to_euler()
        if abs(roll) > 1e-5:
            rot.rotate_axis("Z", roll)
        C.rotation_euler = rot
        return (p_w.x, p_w.y, p_w.z)

    ordered = [
        ("s01_hook_steve",            s["s01_hook_steve"]),
        ("s02_porch_wrist_gps",       s["s02_porch_wrist_gps"]),
        ("s03_quantum_2023",          s["s03_quantum_2023"]),
        ("s04_timeline_flips",        s["s04_timeline_flips"]),
        ("s05_sam_stays_falcon",      s["s05_sam_stays_falcon"]),
        ("s06_john_walker_red_x",     s["s06_john_walker_red_x"]),
        ("s07_avengers_united",       s["s07_avengers_united"]),
        ("s08_yggdrasil_intact",      s["s08_yggdrasil_intact"]),
        ("s09_loki_1949_dissolve",    s["s09_loki_1949_dissolve"]),
        ("s10_victor_family_sunset",  s["s10_victor_family_sunset"]),
        ("s11_wrong_iron_mask",       s["s11_wrong_iron_mask"]),
        ("s12_chalkboard_math",       s["s12_chalkboard_math"]),
        ("s13_lab_reed_lever",        s["s13_lab_reed_lever"]),
        ("s14a_machine_explodes",     s["s14a_machine_explodes"]),
        ("s14b_family_dies_ruins",    s["s14b_family_dies_ruins"]),
        ("s14c_blames_reed_mask",     s["s14c_blames_reed_mask"]),
        ("s15_castle_doom_storm",     s["s15_castle_doom_storm"]),
        ("s16a_wipes_kangs",          s["s16a_wipes_kangs"]),
        ("s16b_storms_end_of_time",   s["s16b_storms_end_of_time"]),
        ("s16c_kills_loki_heart",     s["s16c_kills_loki_heart"]),
        ("s17_empty_palm_keycard",    s["s17_empty_palm_keycard"]),
        ("s18a_616_blindsided",       s["s18a_616_blindsided"]),
        ("s18b_builds_battleworld",   s["s18b_builds_battleworld"]),
        ("s19_memory_wipe_throne",    s["s19_memory_wipe_throne"]),
        ("s20_split_screen_finale",   s["s20_split_screen_finale"]),
    ]

    def reset_all():
        for c in cards:
            c.hide()
        for ob in [
            z1949["crack"], z1949["tva_door"],
            zdeck["q_beam"], zdeck["dust_puff"], zdeck["red_planet"],
            zwar["press"], zwar["red_x"], zwar["war"],
            zcosmos["tl_grp"], zcosmos["ygg_grp"], zcosmos["world_heart"], zcosmos["bw_grp"],
            zlatveria["court"], zlatveria["castle"], zlatveria["bolt"],
            zlab["lab_room"], zlab["board"], zlab["slash"], zlab["mach"], zlab["exp_orb"],
            zlab["ruins"], zlab["kang_vfx"], zlab["keycard"],
            zthrone["throne_grp"], zthrone["wipe_ring"], zthrone["drop_shield"], zthrone["split_grp"],
        ]:
            ob.scale = (0.001, 0.001, 0.001)
        flash_ob.hide_render = flash_ob.hide_viewport = True

    def apply_frame(frame_num: int):
        t = (frame_num - 1) / float(fps)
        beat, b_start, b_end = ordered[0][0], 0.0, total_dur
        for i, (bk, st) in enumerate(ordered):
            if t >= st:
                beat = bk
                b_start = st
                b_end = ordered[i + 1][1] if i + 1 < len(ordered) else total_dur
        lt = max(0.0, t - b_start)
        dur = max(0.22, b_end - b_start)
        p = clamp01(lt / dur)
        ep = ease_out(p)
        bob = abs(math.sin(t * math.pi * 1.4)) * 0.035

        reset_all()
        for d_ob, dx, dy, dz, spd in dust:
            d_ob.location = (dx + math.sin(t * 0.9 + dy) * 0.08, dy, ((dz + t * spd) % 6.0) + 0.15)

        # ---- SHOT 1: "What if Captain America never went back to Peggy?" ----
        if beat == "s01_hook_steve":
            ox = ZONE_1949
            apply_mood(lights, "porch", (ox, 0, 0))
            z1949["crack"].scale = (1, 1, 1)
            cp = set_cam(ox, arc_pos(0, 0, 8.6, 6.2, -0.22, 0.16, 1.45, 1.72, ep), lerp3((0, 0, 1.40), (0, 0, 1.68), ep),
                         lens_mm=lerp(48, 54, ep), shake=0.05 if p > 0.80 else 0.0, t_now=t)
            cards[0].place((ox, 0.0, bob), cp, hero="steve", expr="determined",
                           arm_l_ang=-36, arm_l_bend=54, arm_r_ang=18, arm_r_bend=-18, shield=True, head_tilt=math.sin(t * 2.2) * 2.0)
            cards[1].place((ox - 0.55, 3.4, 0.15), cp, hero="peggy", scale=0.92, expr="smile", emit_boost=0.10)

        # ---- SHOT 2: "After returning the stones in Endgame, Steve doesn't stay for his dance." ----
        elif beat == "s02_porch_wrist_gps":
            ox = ZONE_1949
            apply_mood(lights, "porch", (ox, 0, 0))
            press = ease_out(clamp01((p - 0.44) / 0.42))
            cp = set_cam(ox, arc_pos(0, 0, 8.6, 5.8, 0.20, 0.05, 1.65, 1.38, ep), lerp3((0, 0, 1.35), (0.12, 0, 1.25), ep),
                         lens_mm=lerp(48, 52, ep), t_now=t)
            cards[0].place((ox, 0.0, bob * 0.5), cp, hero="steve", expr="conflicted",
                           arm_l_ang=-14, arm_l_bend=10, arm_r_ang=lerp(22, 62, press), arm_r_bend=lerp(-24, -108, press),
                           briefcase=True, wrist_gps=True, eye_shift=-1.6 * (1 - press), head_tilt=-4.0 * (1 - press))
            cards[1].place((ox - 0.35, 3.4, 0.15), cp, hero="peggy", scale=0.92, expr="smile",
                           arm_l_ang=-40 + math.sin(t * 2.4) * 14, arm_r_ang=40 - math.sin(t * 2.4) * 14, emit_boost=0.12)
            lights["accent"].location = (ox + 0.5, -0.8, 1.3)
            lights["accent"].data.color = lin("48EEFF")[:3]
            lights["accent"].data.energy = 260.0 * press
            if p > 0.92:
                flash_ob.hide_render = flash_ob.hide_viewport = False

        # ---- SHOT 3: "He steps right back into 2023—still young, still holding the shield." ----
        elif beat == "s03_quantum_2023":
            ox = ZONE_DECK
            apply_mood(lights, "daylight", (ox, 0, 0))
            bf = max(0.001, 1.0 - p * 2.2)
            zdeck["q_beam"].scale = (bf, bf, 1.0)
            lift = ease_out(clamp01((p - 0.16) / 0.54))
            cp = set_cam(ox, arc_pos(0, 0, 7.2, 9.8, -0.18, 0.20, 0.55, 1.75, ep), lerp3((0, 0, 0.85), (0, 0, 1.35), ep),
                         lens_mm=lerp(50, 46, ep), t_now=t)
            cards[0].place((ox, 0.0, 0.22 + bob), cp, hero="steve", expr="determined",
                           arm_l_ang=lerp(-18, -48, lift), arm_l_bend=lerp(22, 68, lift), arm_r_ang=24, arm_r_bend=-28, shield=True)

        # ---- SHOT 4: "Right away, the timeline flips." ----
        elif beat == "s04_timeline_flips":
            ox = ZONE_COSMOS
            apply_mood(lights, "space", (ox, 0, 0))
            zcosmos["tl_grp"].scale = (1, 1, 1)
            snap = ease_out(clamp01(p * 1.6))
            zcosmos["branch"].rotation_euler = (0, 0.52 * snap, 0)
            zcosmos["branch"].scale = (1, 1, max(0.05, 1.0 - snap * 0.9))
            rs = 0.2 + snap * 2.5
            zcosmos["tl_ring"].scale = (rs, rs, rs)
            set_cam(ox, lerp3((-1.0, -11.5, 1.8), (1.0, -10.2, 2.2), p), lerp3((-0.3, 0, 2.0), (0.3, 0, 2.0), p),
                    lens_mm=42.0, roll=lerp(-0.04, 0.04, p), t_now=t)

        # ---- SHOT 5: "Sam Wilson never becomes Captain America—he stays Falcon." ----
        elif beat == "s05_sam_stays_falcon":
            ox = ZONE_DECK
            apply_mood(lights, "daylight", (ox, 0, 0))
            land = ease_out(clamp01(p * 2.3))
            zdeck["dust_puff"].scale = (land * 1.2, land * 1.2, max(0.001, 1.0 - p * 1.2))
            cp = set_cam(ox, arc_pos(0, 0, 11.6, 9.8, 0.18, -0.14, 2.85, 1.50, ep), lerp3((0, 0, 1.75), (0, 0, 1.35), ep),
                         lens_mm=46.0, t_now=t)
            cards[0].place((ox - 1.05, 0.0, 0.22 + bob), cp, hero="steve", expr="determined",
                           arm_l_ang=-34, arm_l_bend=50, arm_r_ang=18, arm_r_bend=-18, shield=True, head_tilt=math.sin(p * math.pi) * 4.0, eye_shift=1.4)
            cards[1].place((ox + 1.05, 0.0, 0.22 + (1.0 - land) * 2.6 + bob), cp, hero="sam", expr="smirk",
                           leg_mode="float" if land < 0.85 else "idle", wing_spread=1.0 - land * 0.65, eye_shift=-1.4)

        # ---- SHOT 6: "John Walker never touches the shield..." ----
        elif beat == "s06_john_walker_red_x":
            ox = ZONE_WARROOM
            apply_mood(lights, "press", (ox, 0, 0))
            zwar["press"].scale = (1, 1, 1)
            hit = p >= 0.36
            if hit:
                xs = ease_out(clamp01((p - 0.36) * 4.5))
                zwar["red_x"].scale = (xs, xs, xs)
            cp = set_cam(ox, lerp3((-0.4, -9.4, 1.55), (0.0, -7.0, 1.50), ep), lerp3((0, 0, 1.35), (0, 0, 1.42), ep),
                         lens_mm=lerp(48, 54, ep), roll=-0.04 if hit else 0.0, shake=0.14 if (0.36 <= p <= 0.48) else 0.0, t_now=t)
            cards[0].place((ox - 0.15, 0.0, 0.02), cp, hero="walker", expr="shock" if hit else "smile", sweat=hit,
                           arm_l_ang=-22, arm_r_ang=68, arm_r_bend=-22, eye_shift=1.8)

        # ---- SHOT 7: "...and the Avengers never fall apart because Steve never leaves." ----
        elif beat == "s07_avengers_united":
            ox = ZONE_WARROOM
            apply_mood(lights, "warroom", (ox, 0, 0))
            zwar["war"].scale = (1, 1, 1)
            cp = set_cam(ox, arc_pos(0, 1.2, 15.8, 18.8, -0.14, 0.14, 1.65, 2.65, p), lerp3((0, 1.2, 1.35), (0, 1.4, 1.50), p),
                         lens_mm=40.0, t_now=t)
            cards[0].place((ox,        0.0, bob),        cp, hero="steve",  expr="determined", arm_l_ang=-36, arm_l_bend=54, arm_r_ang=22, shield=True)
            cards[1].place((ox - 1.45, 1.2, bob * 0.8),  cp, hero="sam",    expr="determined", wing_spread=0.45)
            cards[2].place((ox + 1.45, 1.2, bob * 0.8),  cp, hero="thor",   expr="determined", arm_r_ang=42, arm_r_bend=-55, stormbreaker=True)
            cards[3].place((ox - 2.55, 2.5, bob * 0.6),  cp, hero="hulk",   scale=1.18, expr="snarl", arm_l_ang=-32, arm_r_ang=32)
            cards[4].place((ox + 2.55, 2.5, bob * 0.9),  cp, hero="spidey", scale=0.95, expr="determined", arm_l_ang=-38, arm_r_ang=38)

        # ---- SHOT 8: "At first, it looks like Steve just saved the multiverse." ----
        elif beat == "s08_yggdrasil_intact":
            ox = ZONE_COSMOS
            apply_mood(lights, "yggdrasil", (ox, 0, 0))
            zcosmos["ygg_grp"].scale = (1, 1, 1)
            cp = set_cam(ox, arc_pos(0, 0, 14.4, 12.8, -0.22, 0.22, 1.60, 4.60, p), lerp3((0, 0, 2.6), (0, 0, 4.8), p),
                         lens_mm=42.0, t_now=t)
            cards[0].place((ox + 1.05, 0.95, 0.55 + bob * 0.5), cp, hero="loki", expr="calm",
                           arm_l_ang=-44, arm_l_bend=42, arm_r_ang=44, arm_r_bend=-42, loki_heart_lit=True, emit_boost=0.34)

        # ---- SHOT 9: "No 1949 branch means Loki never moves him to Earth-828..." ----
        elif beat == "s09_loki_1949_dissolve":
            ox = ZONE_1949
            apply_mood(lights, "porch", (ox, 0, 0))
            dissolve = max(0.001, 1.0 - clamp01((p - 0.62) / 0.38))
            z1949["tva_door"].scale = (dissolve, 1.0, dissolve)
            cp = set_cam(ox, arc_pos(0, 0, 11.2, 14.2, 0.18, -0.18, 1.55, 2.15, p), lerp3((0, 0, 1.30), (0, 0, 1.45), p),
                         lens_mm=46.0, t_now=t)
            cards[0].place((ox - 1.15, 0.0, 0.0), cp, hero="steve", scale=dissolve, expr="calm", ghost_col=(255, 215, 145), emit_boost=0.45)
            cards[1].place((ox - 0.25, 0.9, 0.0), cp, hero="peggy", scale=0.94 * dissolve, expr="smile", ghost_col=(255, 200, 140), emit_boost=0.45)
            cards[2].place((ox + 1.10, 0.2, bob * 0.5), cp, hero="loki", scale=dissolve, expr="calm",
                           arm_l_ang=-44, arm_l_bend=54, arm_r_ang=44, arm_r_bend=-54, ghost_col=(80, 245, 155), emit_boost=0.55)

        # ---- SHOT 10: "Without Steve ever going there, Doctor Doom's family survives... right?" ----
        elif beat == "s10_victor_family_sunset":
            ox = ZONE_LATVERIA
            apply_mood(lights, "sunset", (ox, 0, 0))
            zlatveria["court"].scale = (1, 1, 1)
            fp = min(p, 0.85)  # Dead freeze-frame on "...right?"
            cp = set_cam(ox, arc_pos(0, 0, 12.6, 10.8, -0.16, 0.14, 1.48, 1.62, fp), lerp3((0, 0, 1.28), (0, 0, 1.38), fp),
                         lens_mm=46.0, t_now=t if p < 0.85 else 0.0)
            cards[0].place((ox,        0.0, 0.0), cp, hero="victor", expr="smile", arm_l_ang=-36, arm_l_bend=42, arm_r_ang=32, arm_r_bend=-38)
            cards[1].place((ox - 1.25, 0.2, 0.0), cp, hero="wife",   scale=0.95, expr="smile")
            cards[2].place((ox + 1.15, 0.2, 0.0), cp, hero="son",    scale=0.68, expr="smile")

        # ---- SHOT 11: "Wrong." (Pitch-black strobe smash-cut onto Doom's cold iron mask!) ----
        elif beat == "s11_wrong_iron_mask":
            ox = ZONE_LAB
            apply_mood(lights, "dark_mask", (ox, 0, 0))
            lights["accent"].location = (ox, -1.5, 2.0)
            lights["accent"].data.color = lin("FF2430" if frame_num % 3 == 0 else "28FF78")[:3]
            lights["accent"].data.energy = 320.0
            cp = set_cam(ox, lerp3((0.0, -6.4, 1.75), (0.0, -4.8, 1.92), ep), (0.0, 0.0, 1.90),
                         lens_mm=lerp(52, 56, ep), roll=-0.05, shake=0.12, t_now=t)
            cards[0].place((ox, 0.0, 0.0), cp, hero="doom", scale=1.06, expr="determined", emit_boost=0.38)

        # ---- SHOT 12: "Look closely at Doom's chalkboard in Doomsday—his math read 2.0024 instead of 2.0023." ----
        elif beat == "s12_chalkboard_math":
            ox = ZONE_LAB
            apply_mood(lights, "lab", (ox, 0, 0))
            zlab["lab_room"].scale = (1, 1, 1)
            zlab["board"].scale = (1, 1, 1)
            show_fix = ease_out(clamp01((p - 0.36) / 0.25))
            zlab["slash"].scale = (max(0.001, show_fix), 1.0, max(0.001, show_fix))
            set_cam(ox, lerp3((-0.3, -9.2, 2.20), (0.1, -7.8, 2.20), ep), (0.0, 0.0, 2.20),
                    lens_mm=lerp(46, 50, ep), roll=-0.06, t_now=t)

        # ---- SHOT 13: "Steve didn't cause the blast; Victor's own calculation mistake did." ----
        elif beat == "s13_lab_reed_lever":
            ox = ZONE_LAB
            apply_mood(lights, "lab", (ox, 0, 0))
            zlab["lab_room"].scale = (1, 1, 1)
            zlab["mach"].scale = (1, 1, 1)
            slam = ease_out(clamp01((p - 0.54) / 0.36))
            zlab["lever"].rotation_euler = (-1.15 * slam, 0, 0)
            if p > 0.93:
                flash_ob.hide_render = flash_ob.hide_viewport = False
            cp = set_cam(ox, arc_pos(0, 0, 12.2, 10.8, -0.18, 0.18, 1.68, 1.45, p), lerp3((-0.12, 0, 1.40), (0.12, 0, 1.30), p),
                         lens_mm=46.0, t_now=t)
            cards[0].place((ox - 1.05, 0.0, bob), cp, hero="reed", expr="worried", sweat=True, arm_l_ang=-24, arm_r_ang=74, arm_r_bend=-18, eye_shift=1.6)
            cards[1].place((ox + 1.05, 0.0, bob), cp, hero="victor", expr="smirk", arm_l_ang=-54, arm_l_bend=44,
                           arm_r_ang=lerp(36, 62, slam), arm_r_bend=lerp(-40, 28, slam), eye_shift=-1.2)

        # ---- SHOT 14a: "Even without Steve, the machine still explodes," ----
        elif beat == "s14a_machine_explodes":
            ox = ZONE_LAB
            apply_mood(lights, "lab", (ox, 0, 0))
            zlab["lab_room"].scale = (1, 1, 1)
            zlab["mach"].scale = (1, 1, 1)
            bs = 0.4 + ep * 3.2
            zlab["exp_orb"].scale = (bs, bs, bs)
            lights["accent"].location = (ox, -1.5, 1.9)
            lights["accent"].data.color = lin("28FF78")[:3]
            lights["accent"].data.energy = 520.0
            set_cam(ox, lerp3((0.0, -10.2, 1.80), (0.0, -13.4, 2.20), ep), (0.0, 0.0, 1.85),
                    lens_mm=44.0, roll=0.04, shake=0.16, t_now=t)

        # ---- SHOT 14b: "Doom's family still dies," ----
        elif beat == "s14b_family_dies_ruins":
            ox = ZONE_LAB
            apply_mood(lights, "ruins", (ox, 0, 0))
            zlab["ruins"].scale = (1, 1, 1)
            cp = set_cam(ox, arc_pos(0, 0, 8.8, 7.0, 0.18, -0.14, 2.55, 1.25, p), lerp3((0, 0, 1.35), (0, 0, 1.05), p),
                         lens_mm=50.0, t_now=t)
            cards[0].place((ox, 0.0, 0.0), cp, hero="victor", expr="shock", leg_mode="kneel",
                           arm_l_ang=-88, arm_l_bend=125, arm_r_ang=88, arm_r_bend=-125, head_tilt=8.0)

        # ---- SHOT 14c: "and his ego simply blames Reed Richards instead." ----
        elif beat == "s14c_blames_reed_mask":
            ox = ZONE_LAB
            apply_mood(lights, "dark_mask", (ox, 0, 0))
            zlab["lab_room"].scale = (1, 1, 1)
            cp = set_cam(ox, lerp3((0.3, -6.4, 1.80), (0.0, -4.9, 1.92), ep), (0.0, 0.0, 1.90),
                         lens_mm=lerp(52, 56, ep), roll=0.04, t_now=t)
            cards[0].place((ox, 0.0, 0.0), cp, hero="doom", scale=1.06, expr="determined",
                           arm_l_ang=-80 * (1 - ep * 0.5), arm_l_bend=110, arm_r_ang=80 * (1 - ep * 0.5), arm_r_bend=-110, emit_boost=0.38)
            if 0.15 < p < 0.62:
                cards[1].place((ox, -0.35, 0.95), cp, hero="reed", scale=0.45, expr="worried", ghost_col=(140, 225, 255), emit_boost=0.65)

        # ---- SHOT 15: "So the nightmare still plays out." ----
        elif beat == "s15_castle_doom_storm":
            ox = ZONE_LATVERIA
            apply_mood(lights, "storm", (ox, 0, 0))
            zlatveria["castle"].scale = (1, 1, 1)
            bolt_on = 0.20 <= p <= 0.76
            zlatveria["bolt"].scale = (1, 1, 1) if bolt_on else (0.001, 0.001, 0.001)
            if bolt_on:
                lights["accent"].location = (ox, 2.5, 9.0)
                lights["accent"].data.color = lin("28FF78")[:3]
                lights["accent"].data.energy = 700.0
            set_cam(ox, arc_pos(0, 0, 20.5, 15.8, -0.16, 0.14, 2.6, 4.2, p), lerp3((0, 0, 4.5), (0, 0, 5.0), p),
                    lens_mm=40.0, t_now=t)

        # ---- SHOT 16a: "Doom wipes out the Kangs," ----
        elif beat == "s16a_wipes_kangs":
            ox = ZONE_LAB
            apply_mood(lights, "lab", (ox, 0, 0))
            zlab["lab_room"].scale = (1, 1, 1)
            zlab["kang_vfx"].scale = (1, 1, 1)
            zlab["kang_helm"].rotation_euler = (ep * 3.0, ep * 2.0, 0)
            cp = set_cam(ox, arc_pos(0, 0, 13.4, 12.0, -0.16, 0.16, 1.60, 1.45, p), lerp3((-0.1, 0, 1.35), (0.1, 0, 1.35), p),
                         lens_mm=44.0, roll=-0.04, t_now=t)
            cards[0].place((ox - 1.25, 0.0, 0.0), cp, hero="doom", scale=1.06, expr="determined", arm_l_ang=-24, arm_r_ang=84, arm_r_bend=-8)
            cards[1].place((ox + 1.35, 0.0, 0.15 * ep), cp, hero="kang", scale=max(0.15, 1.0 - ep * 0.8), tilt_roll=ep * 0.35, expr="shock", arm_l_ang=-60, arm_r_ang=60)

        # ---- SHOT 16b: "storms the End of Time," ----
        elif beat == "s16b_storms_end_of_time":
            ox = ZONE_COSMOS
            apply_mood(lights, "yggdrasil", (ox, 0, 0))
            zcosmos["ygg_grp"].scale = (1, 1, 1)
            cp = set_cam(ox, arc_pos(0, 0, 12.6, 10.6, -0.20, 0.20, 1.40, 5.20, p), lerp3((0, 0, 2.2), (0, 0, 5.2), p),
                         lens_mm=44.0, t_now=t)
            cards[0].place((ox, 0.0, lerp(0.5, 4.0, ep)), cp, hero="doom", scale=1.05, expr="determined", leg_mode="float",
                           arm_l_ang=-145, arm_l_bend=10, arm_r_ang=145, arm_r_bend=-10, emit_boost=0.35)

        # ---- SHOT 16c: "and kills Loki to rip out the World Heart." ----
        elif beat == "s16c_kills_loki_heart":
            ox = ZONE_COSMOS
            apply_mood(lights, "yggdrasil", (ox, 0, 0))
            zcosmos["ygg_grp"].scale = (1, 1, 1)
            zcosmos["world_heart"].scale = (1, 1, 1)
            zcosmos["world_heart"].location = (ox + lerp(0.60, -0.15, ep), -0.35, 1.45)
            zcosmos["world_heart"].rotation_euler = (t * 2.0, t * 2.6, 0)
            cp = set_cam(ox, arc_pos(0, 0, 12.2, 10.4, -0.18, 0.14, 1.75, 1.55, ep), lerp3((0, 0, 1.45), (0, 0, 1.50), ep),
                         lens_mm=lerp(46, 48, ep), roll=-0.04, shake=0.10 if p < 0.30 else 0.0, t_now=t)
            cards[0].place((ox - 1.05, 0.0, 0.0), cp, hero="doom", scale=1.05, expr="determined", arm_l_ang=-24, arm_r_ang=86, arm_r_bend=-10)
            cards[1].place((ox + 1.05, 0.3, 0.25), cp, hero="loki", tilt_roll=0.24 * ep, expr="lifeless", arm_l_ang=-36, arm_r_ang=36, head_tilt=18 * ep, loki_heart_lit=False)

        # ---- SHOT 17: "Except now, Steve never got Loki's TVA keycard on Earth-828." ----
        elif beat == "s17_empty_palm_keycard":
            ox = ZONE_LAB
            apply_mood(lights, "warroom", (ox, 0, 0))
            zlab["lab_room"].scale = (1, 1, 1)
            if p < 0.48 and (frame_num % 3 != 0):
                zlab["keycard"].scale = (1, 1, 1)
                zlab["keycard"].rotation_euler = (0.25, 0, t * 2.0)
            cp = set_cam(ox, arc_pos(0, 0, 6.8, 9.6, 0.14, -0.16, 1.45, 1.80, ep), lerp3((0.12, 0, 1.35), (0, 0, 1.55), ep),
                         lens_mm=lerp(52, 48, ep), t_now=t)
            cards[0].place((ox, 0.0, bob * 0.5), cp, hero="steve", expr="worried", arm_l_ang=-20, arm_r_ang=58, arm_r_bend=-85, head_tilt=4 * (1 - p))

        # ---- SHOT 18a: "Earth-616 is completely blindsided," ----
        elif beat == "s18a_616_blindsided":
            ox = ZONE_DECK
            apply_mood(lights, "incursion", (ox, 0, 0))
            zdeck["red_planet"].scale = (1, 1, 1)
            zdeck["red_planet"].location = (ox, 24.0 - ep * 3.5, 12.0 - ep * 1.4)
            cp = set_cam(ox, lerp3((-0.5, -12.2, 1.20), (0.5, -12.8, 1.05), p), lerp3((0, 0, 1.50), (0, 0, 4.60), ep),
                         lens_mm=42.0, shake=0.06, t_now=t)
            cards[0].place((ox,        0.0, 0.22), cp, hero="steve", expr="shock", sweat=True, arm_l_ang=-44, arm_l_bend=54, arm_r_ang=34, shield=True, head_tilt=-8)
            cards[1].place((ox - 1.45, 0.6, 0.22), cp, hero="sam",   expr="shock", sweat=True, wing_spread=0.35, head_tilt=-10)
            cards[2].place((ox + 1.45, 0.6, 0.22), cp, hero="thor",  expr="shock", sweat=True, stormbreaker=True, head_tilt=10)

        # ---- SHOT 18b: "and Doom still builds Battleworld." ----
        elif beat == "s18b_builds_battleworld":
            ox = ZONE_COSMOS
            apply_mood(lights, "space", (ox, 0, 0))
            zcosmos["bw_grp"].scale = (1, 1, 1)
            rad_c = lerp(4.2, 2.2, ep)
            for ch, a, elev in zcosmos["bw_chunks"]:
                ch.location = (ox + math.cos(a + t * 0.4) * rad_c, math.sin(a + t * 0.4) * rad_c, 1.7 + elev * rad_c * 0.55)
            cp = set_cam(ox, arc_pos(0, 0, 14.0, 18.0, -0.20, 0.20, 2.4, 3.6, p), lerp3((0, 0, 2.6), (0, 0, 2.8), p),
                         lens_mm=42.0, t_now=t)
            cards[0].place((ox, 0.0, 3.3 + 0.14 * math.sin(t * 3.0)), cp, hero="god_doom", scale=1.08, expr="determined", leg_mode="float",
                           arm_l_ang=-55, arm_r_ang=55, emit_boost=0.36)

        # ---- SHOT 19: "Worse, with no grudge against Steve, Doom wipes his memory like everyone else..." ----
        elif beat == "s19_memory_wipe_throne":
            ox = ZONE_THRONE
            apply_mood(lights, "battleworld", (ox, 0, 0))
            zthrone["throne_grp"].scale = (1, 1, 1)
            wiped = p >= 0.48
            if 0.20 <= p <= 0.64:
                wp = (p - 0.20) / 0.44
                ws = 0.4 + wp * 4.5
                zthrone["wipe_ring"].scale = (ws, ws, ws)
                zthrone["wipe_ring"].location = (ox, lerp(3.4, -1.0, wp), lerp(3.6, 1.8, wp))
            if wiped:
                zthrone["drop_shield"].scale = (1, 1, 1)
            cam_p = ease_out(clamp01((p - 0.14) / 0.56))
            cp = set_cam(ox, lerp3((0.6, -10.5, 4.60), (-0.3, -6.8, 1.75), cam_p), lerp3((0, 3.6, 4.00), (0, 0, 1.65), cam_p),
                         lens_mm=lerp(46, 52, cam_p), t_now=t)
            cards[0].place((ox, 4.1, 2.05), cp, hero="god_doom", scale=1.05, expr="determined", leg_mode="sit",
                           arm_l_ang=-20, arm_r_ang=62 if p < 0.46 else 24, arm_r_bend=-30)
            cards[1].place((ox, 0.0, 0.0 if wiped else bob), cp, hero="steve",
                           expr="blank_white" if wiped else "determined",
                           arm_l_ang=-10 if wiped else -36, arm_l_bend=6 if wiped else 54,
                           arm_r_ang=10 if wiped else 22, arm_r_bend=-6 if wiped else -22,
                           head_tilt=7.0 if wiped else 0.0, shield=not wiped)

        # ---- SHOT 20: "So was Doomsday really Steve's fault, or just Doom's ego?" (Split-Screen — ZERO text!) ----
        else:
            ox = ZONE_THRONE
            apply_mood(lights, "split", (ox, 0, 0))
            zthrone["split_grp"].scale = (1, 1, 1)
            cp = set_cam(ox, lerp3((0.0, -10.8, 1.65), (0.0, -9.6, 1.65), p), (0.0, 0.0, 1.60), lens_mm=46.0, t_now=t)
            cards[0].place((ox - 0.98, 0.0, bob), cp, hero="steve", expr="determined", arm_l_ang=-36, arm_l_bend=54, arm_r_ang=20, shield=True, eye_shift=1.4, emit_boost=0.34)
            cards[1].place((ox + 0.98, 0.0, bob), cp, hero="god_doom", scale=1.05, expr="determined", arm_l_ang=-26, arm_r_ang=38, emit_boost=0.34)

        bpy.context.view_layer.update()

    # High-Craft Blender 4.2 Cycles Settings (OpenImageDenoise + Adaptive Sampling + Transparent Alpha Cards!)
    S.render.engine = "CYCLES"
    S.cycles.device = "CPU"
    S.cycles.samples = A.samples
    S.cycles.use_adaptive_sampling = True
    S.cycles.adaptive_threshold = 0.025
    S.cycles.use_denoising = True
    S.cycles.denoiser = "OPENIMAGEDENOISE"
    S.cycles.transparent_max_bounces = 64
    S.cycles.max_bounces = 6
    S.cycles.diffuse_bounces = 2
    S.cycles.glossy_bounces = 3
    S.cycles.transmission_bounces = 6
    S.cycles.sample_clamp_indirect = 4.0
    S.render.use_persistent_data = True
    S.render.resolution_x = A.res
    S.render.resolution_y = A.res * 16 // 9
    S.render.resolution_percentage = 100
    S.render.fps = fps
    S.render.image_settings.file_format = "PNG"
    S.view_settings.view_transform = "Standard"
    S.view_settings.look = "None"
    S.view_settings.exposure = -0.02

    os.makedirs(A.out, exist_ok=True)
    if A.frames.strip():
        frame_list = [int(x.strip()) for x in A.frames.split(",") if x.strip()]
    else:
        frame_list = list(range(A.start, A.end + 1))

    for f in frame_list:
        t0 = time.time()
        apply_frame(f)
        S.render.filepath = os.path.abspath(os.path.join(A.out, f"f_{f:04d}.png"))
        bpy.ops.render.render(write_still=True)
        print(f"Rendered f_{f:04d}.png in {time.time() - t0:.1f}s", flush=True)

if __name__ == "__main__":
    main()
