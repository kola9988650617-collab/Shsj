"""7 Ultra-Dense, Razor-Sharp 3D PBR Movie Environments for Blender 4.2 Cycles.
Every zone is packed with 25-55 sculpted 3D architectural, landscape, and lighting meshes
(ZERO empty backgrounds, ZERO blurry DoF!) isolated 90m apart along X.
"""
import math
import random
import bpy

from world_core import (
    lin, mat, make_tiled_floor_mat, make_outline_mat,
    empty, box, ball, cyl, cone, torus, tube, finish,
)

ZONE_1949     = 0.0
ZONE_DECK     = 90.0
ZONE_WARROOM  = 180.0
ZONE_COSMOS   = 270.0
ZONE_LATVERIA = 360.0
ZONE_LAB      = 450.0
ZONE_THRONE   = 540.0

def make_3d_text(body, loc, size, m, parent, rot=(math.pi / 2, 0, 0), align="CENTER"):
    cu = bpy.data.curves.new("txt3d", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = 0.014
    ob = bpy.data.objects.new("txt3d", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(m)
    bpy.context.view_layer.update()
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob

def build_shared_mats():
    return dict(
        ol            = make_outline_mat(),
        wood_clap     = mat("wood_clap", "4B3529", "34231B", rough=0.68, bump=0.28, bscale=24, stretch=(1, 1, 6)),
        wood_trim     = mat("wood_trim", "E2DDD4", "C8C2B8", rough=0.45, bump=0.08, bscale=18),
        roof_slate    = mat("roof_slate", "24212C", "16141C", rough=0.72, bump=0.32, bscale=22),
        warm_win      = mat("warm_win", "FFC86A", emit=5.2),
        lantern_e     = mat("lantern_e", "FFD984", emit=9.5),
        tree_dark     = mat("tree_dark", "173626", "0E2418", rough=0.82, bump=0.42, bscale=10),
        tree_pine     = mat("tree_pine", "1E5238", "123826", rough=0.78, bump=0.38, bscale=12),
        trunk         = mat("trunk", "3E281B", "2A1A11", rough=0.84, bump=0.45, bscale=18),
        mtn_blue      = mat("mtn_blue", "4C729C", "365578", rough=0.82, bump=0.35, bscale=6),
        lake_water    = mat("lake_water", "2474B8", "1A5892", rough=0.07, coat=0.75, bump=0.06, bscale=28),
        hq_steel      = mat("hq_steel", "42566E", "2D3D50", rough=0.34, metal=0.78, bump=0.12, bscale=16),
        hq_glass      = mat("hq_glass", "8CD4FF", emit=1.6, rough=0.12, coat=0.6),
        metal_bright  = mat("metal_bright", "A6B2C0", "7C8999", rough=0.26, metal=0.92, bump=0.08, bscale=20),
        metal_dark    = mat("metal_dark", "262E3A", "1A2029", rough=0.36, metal=0.85, bump=0.10, bscale=18),
        press_white   = mat("press_white", "EDF0F5", "D8DEE8", rough=0.42, bump=0.06, bscale=16),
        press_navy    = mat("press_navy", "1D3C7A", "142B5A", rough=0.45, bump=0.08),
        press_red     = mat("press_red", "C8262E", "9A1A20", rough=0.38, bump=0.08),
        holo_blue     = mat("holo_blue", "22A8FF", emit=3.2, rough=0.15, alpha=0.72),
        war_wall      = mat("war_wall", "152236", "0E1726", rough=0.52, metal=0.35, bump=0.18, bscale=14),
        obsidian      = mat("obsidian", "141D20", "0B1114", rough=0.24, metal=0.35, coat=0.45, bump=0.22, bscale=12),
        stone_sun     = mat("stone_sun", "D6A678", "B68256", rough=0.64, bump=0.26, bscale=14),
        stone_dark    = mat("stone_dark", "182028", "0E141A", rough=0.72, bump=0.38, bscale=10),
        lab_wall      = mat("lab_wall", "162228", "0E171C", rough=0.58, metal=0.25, bump=0.22, bscale=16),
        lab_glass     = mat("lab_glass", "32E088", emit=1.1, rough=0.12, trans=0.75, alpha=0.42),
        slate_board   = mat("slate_board", "13221D", "0D1915", rough=0.78, bump=0.18, bscale=30),
        chalk_white   = mat("chalk_white", "F2F7F4", emit=2.8),
        marble_white  = mat("marble_white", "F0F2F7", "DCE2EC", rough=0.18, coat=0.55, bump=0.08, bscale=10),
        gold          = mat("gold", "E8B93A", "C49322", rough=0.22, metal=0.96, bump=0.06, bscale=18),
        # High-energy emissive VFX materials
        cyan_e        = mat("cyan_e", "48EEFF", emit=8.5, bump=0.0),
        emerald_e     = mat("emerald_e", "28FF78", emit=9.5, bump=0.0),
        gold_e        = mat("gold_e", "FFD24C", emit=8.0, bump=0.0),
        red_e         = mat("red_e", "FF2430", emit=10.0, bump=0.0),
        orange_tva    = mat("orange_tva", "FF8A22", emit=8.5, bump=0.0),
        ember_e       = mat("ember_e", "FF5A16", emit=8.5, bump=0.0),
        white_wave    = mat("white_wave", "FFF8DC", emit=7.0, trans=0.70, alpha=0.44, bump=0.0),
        smoke_green   = mat("smoke_green", "1FA658", emit=1.6, rough=0.80, trans=0.55, alpha=0.46, bump=0.15),
        planet_red    = mat("planet_red", "C83822", "8E1E14", rough=0.52, emit=1.6, bump=0.42, bscale=6),
        planet_chunk  = mat("planet_chunk", "3A6844", "264A30", rough=0.68, bump=0.45, bscale=8),
        kang_purple   = mat("kang_purple", "682894", "48186A", rough=0.36, metal=0.65),
        kang_blue     = mat("kang_blue", "3C78D8", "2856A8", rough=0.35),
        cap_red       = mat("cap_red", "D0282C", rough=0.30, coat=0.40, bump=0.05),
        cap_navy      = mat("cap_navy", "1D3C7A", rough=0.32, coat=0.40, bump=0.05),
        split_left    = mat("split_left", "0B1D42", "061028", rough=0.65),
        split_right   = mat("split_right", "0B2618", "1C0B0E", rough=0.65),
    )

def _floor_plane(parent, loc, material, size=56):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    ob = bpy.context.object
    ob.data.materials.append(material)
    bpy.context.view_layer.update()
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob

def _add_point(parent, name, loc, hex_col, energy, radius=0.4):
    l = bpy.data.lights.new(name, "POINT")
    l.color = lin(hex_col)[:3]
    l.energy = energy
    l.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    bpy.context.view_layer.update()
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob

# ============================================================================
# ZONE 1 (X = 0): 1949 SUBURBAN PORCH & HOUSE AT NIGHT (Shots 1, 2, 9)
# ============================================================================
def build_zone_1949(M):
    ox = ZONE_1949
    g = empty("Z_1949", (ox, 0, 0))
    ol = M["ol"]

    # Textured wooden plank porch deck + yard ground
    _floor_plane(g, (ox, 2.0, 0.0), make_tiled_floor_mat("fl_porch", "4C3426", "24160E", rough=0.28, coat=0.35, scale=5.0))

    # Front porch raised step edge
    box((ox, -2.4, 0.08), (11.5, 0.5, 0.16), M["wood_clap"], 0.03, g)

    # Clapboard wooden 1949 house facade with horizontal 3D siding planks!
    box((ox - 3.9, 3.8, 2.8), (4.6, 0.45, 5.8), M["wood_clap"], 0.03, g, ol=ol)
    box((ox + 3.9, 3.8, 2.8), (4.6, 0.45, 5.8), M["wood_clap"], 0.03, g, ol=ol)
    box((ox, 3.8, 4.95), (3.6, 0.45, 1.5), M["wood_clap"], 0.03, g)
    box((ox, 3.8, 0.65), (3.6, 0.45, 1.3), M["wood_clap"], 0.03, g)
    # Pitched 3D porch roof overhang + gable
    box((ox, 2.2, 5.85), (13.4, 5.2, 0.42), M["roof_slate"], 0.06, g, rot=(0.14, 0, 0), ol=ol)
    box((ox, -0.35, 5.38), (13.4, 0.28, 0.42), M["wood_trim"], 0.03, g)

    # Glowing Golden Multi-Pane Living Room Window & Front Doorway!
    box((ox, 3.62, 2.80), (3.45, 0.16, 3.05), M["wood_trim"], 0.03, g)
    box((ox, 3.95, 2.80), (3.20, 0.10, 2.82), M["warm_win"], 0.01, g)
    # 3D Window Mullions & Sill
    box((ox, 3.60, 2.80), (0.12, 0.16, 2.85), M["wood_trim"], 0.02, g)
    box((ox, 3.60, 2.80), (3.25, 0.16, 0.12), M["wood_trim"], 0.02, g)
    box((ox, 3.48, 1.32), (3.65, 0.34, 0.16), M["wood_trim"], 0.02, g)
    _add_point(g, "p_win_glow", (ox, 2.8, 2.7), "FFC46A", 380.0, 1.2)

    # White Porch Columns, Balustrade Railings & Hanging Warm Lantern!
    for sx in (-3.2, 3.2):
        box((ox + sx, 0.65, 2.70), (0.34, 0.34, 5.4), M["wood_trim"], 0.03, g, ol=ol)
        box((ox + sx, 0.65, 0.22), (0.50, 0.50, 0.44), M["wood_trim"], 0.03, g)
    for sx in (-4.8, 4.8):
        box((ox + sx, 0.65, 1.15), (2.9, 0.16, 0.14), M["wood_trim"], 0.02, g)
        for k in range(5):
            bx = ox + sx - 1.1 + k * 0.55
            box((bx, 0.65, 0.62), (0.09, 0.09, 1.05), M["wood_trim"], 0.01, g)

    # Practical glowing warm brass porch lantern hanging left of doorway
    cyl((ox - 2.35, 2.2, 4.35), 0.03, 0.9, M["metal_dark"], g)
    box((ox - 2.35, 2.2, 3.72), (0.36, 0.36, 0.50), M["lantern_e"], 0.04, g)
    _add_point(g, "p_lantern", (ox - 2.35, 1.85, 3.65), "FFD278", 220.0, 0.5)

    # 3D Suburban Yard Trees & Bushes flanking house + Glowing Full Moon in night sky!
    for tx, ty, sc in [(-6.8, 5.8, 1.2), (-5.2, 7.2, 0.95), (6.4, 5.6, 1.3), (5.0, 7.4, 1.0)]:
        cyl((ox + tx, ty, 1.5 * sc), 0.28 * sc, 3.0 * sc, M["trunk"], g)
        ball((ox + tx, ty, 3.6 * sc), (1.7 * sc, 1.5 * sc, 1.6 * sc), M["tree_dark"], g, seg=14)
        ball((ox + tx + 0.7 * sc, ty - 0.3, 3.2 * sc), (1.2 * sc, 1.1 * sc, 1.2 * sc), M["tree_dark"], g, seg=12)
    ball((ox - 5.8, 22.0, 9.8), (1.35, 1.35, 1.35), M["lantern_e"], g, seg=24)

    # Shot 1: Cracking 3D Emerald Rift & Volumetric Green Smoke pouring out of the 1949 doorway!
    crack_grp = empty("S1_CRACK", (ox, 3.15, 2.4), g)
    tube([(ox, 3.15, 0.4), (ox + 0.22, 3.15, 1.9), (ox - 0.16, 3.15, 3.4), (ox + 0.10, 3.15, 4.7)], [0.06, 0.12, 0.10, 0.05], M["emerald_e"], crack_grp)
    for i in range(8):
        ball((ox + (i - 3.5) * 0.55, 2.75 - (i % 2) * 0.35, 0.8 + (i % 3) * 0.95), (0.62, 0.45, 0.58), M["smoke_green"], crack_grp, seg=14)

    # Shot 9: Glowing Orange 3D TVA Time Door!
    tva_door = empty("S9_TVA_DOOR", (ox + 2.0, 2.1, 1.85), g)
    box((ox + 2.0, 2.1, 1.85), (1.95, 0.16, 3.65), M["orange_tva"], 0.06, tva_door)
    box((ox + 2.0, 2.1, 1.85), (2.15, 0.10, 3.85), M["gold_e"], 0.04, tva_door)

    return {"group": g, "crack": crack_grp, "tva_door": tva_door}

# ============================================================================
# ZONE 2 (X = 90): LAKESIDE ENDGAME QUANTUM DECK & AVENGERS HQ (Shots 3, 5, 18a)
# ============================================================================
def build_zone_deck(M):
    ox = ZONE_DECK
    g = empty("Z_DECK", (ox, 0, 0))
    ol = M["ol"]

    # Beveled metallic Avengers Landing Deck floor + Reflective Lake Water beyond!
    _floor_plane(g, (ox, -2.0, 0.0), make_tiled_floor_mat("fl_deck", "687A8E", "384656", rough=0.22, coat=0.40, scale=4.0), size=26)
    box((ox, 18.0, -0.18), (64.0, 28.0, 0.12), M["lake_water"], 0.0, g)

    # Sculpted Circular Endgame Quantum Platform + Glowing Cyan/Gold Rings!
    cyl((ox, 0.0, 0.09), 2.55, 0.18, M["metal_bright"], g, seg=42, ol=ol)
    cyl((ox, 0.0, 0.19), 2.15, 0.05, M["metal_dark"], g, seg=36)
    torus((ox, 0.0, 0.22), 2.10, 0.055, M["cyan_e"], g)
    torus((ox, 0.0, 0.22), 1.35, 0.040, M["gold_e"], g)
    for k in range(6):
        a = math.tau * k / 6
        box((ox + math.cos(a) * 2.32, math.sin(a) * 2.32, 0.20), (0.38, 0.18, 0.18), M["metal_bright"], 0.03, g, rot=(0, 0, a))

    # Multi-Tiered 3D Avengers HQ Compound Glass & Steel Buildings flanking the deck!
    for bx, by, bw, bd, bh in [(-7.2, 8.5, 4.4, 3.6, 7.2), (-3.8, 10.5, 3.2, 3.0, 5.2), (6.8, 8.2, 4.8, 3.8, 8.0), (3.6, 11.0, 3.0, 2.8, 5.0)]:
        box((ox + bx, by, bh * 0.5), (bw, bd, bh), M["hq_steel"], 0.06, g, ol=ol)
        for wz in range(1, int(bh)):
            box((ox + bx, by - bd * 0.51, wz + 0.35), (bw * 0.82, 0.08, 0.34), M["hq_glass"], 0.01, g)

    # 20 Sculpted 3D Shoreline Pine Trees + Distant Blue Mountain Peaks!
    rng = random.Random(2023)
    for i in range(20):
        tx = -14.0 + i * 1.48 + rng.uniform(-0.3, 0.3)
        ty = 12.5 + rng.uniform(-0.8, 2.5)
        th = rng.uniform(2.2, 4.4)
        cyl((ox + tx, ty, th * 0.22), 0.14, th * 0.45, M["trunk"], g, seg=8)
        cone((ox + tx, ty, th * 0.55), th * 0.34, 0.04, th * 0.72, M["tree_pine"], g, seg=8)
        cone((ox + tx, ty, th * 0.82), th * 0.26, 0.03, th * 0.55, M["tree_pine"], g, seg=8)

    for mx, my, mr, mh in [(-14, 32, 11, 10), (-3, 36, 14, 13), (9, 34, 12, 11.5), (19, 31, 10, 9.5)]:
        cone((ox + mx, my, mh * 0.45), mr, 0.5, mh, M["mtn_blue"], g, seg=6)

    # Shot 3: Translucent Dropping Cyan Quantum Beam!
    q_beam = empty("S3_QBEAM", (ox, 0.0, 4.5), g)
    cyl((ox, 0.0, 4.5), 1.15, 9.0, M["white_wave"], q_beam, seg=28)
    torus((ox, 0.0, 1.8), 1.25, 0.06, M["cyan_e"], q_beam)
    torus((ox, 0.0, 3.6), 1.25, 0.05, M["cyan_e"], q_beam)

    # Shot 5: Thruster Landing Dust Puffs under Falcon's boots!
    dust_puff = empty("S5_DUST", (ox + 1.05, 0.0, 0.25), g)
    for i in range(8):
        a = math.tau * i / 8
        ball((ox + 1.05 + math.cos(a) * 0.70, math.sin(a) * 0.60, 0.24), (0.34, 0.34, 0.22), M["white_wave"], dust_puff, seg=12)

    # Shot 18a: Colossal Textured Blood-Red Colliding Planet looming right over Avengers HQ!
    red_planet = empty("S18A_PLANET", (ox, 24.0, 12.0), g)
    ball((ox, 24.0, 12.0), (8.6, 8.6, 8.6), M["planet_red"], red_planet, seg=40)
    torus((ox, 22.0, 12.0), 9.1, 0.22, M["ember_e"], red_planet, rot=(math.pi / 2, 0, 0))

    return {"group": g, "q_beam": q_beam, "dust_puff": dust_puff, "red_planet": red_planet}

# ============================================================================
# ZONE 3 (X = 180): PRESS CONFERENCE STAGE & HOLOGRAPHIC WAR ROOM (Shots 6, 7)
# ============================================================================
def build_zone_warroom(M):
    ox = ZONE_WARROOM
    g = empty("Z_WARROOM", (ox, 0, 0))
    ol = M["ol"]

    _floor_plane(g, (ox, 2.0, 0.0), make_tiled_floor_mat("fl_war", "24364E", "101C2C", rough=0.16, coat=0.55, scale=4.5))

    # Shot 6: Sterile White Press Stage + Overhead Lighting Truss + Empty Shield Pedestal + Giant 3D RED X!
    press_grp = empty("S6_PRESS", (ox, 0, 0), g)
    _floor_plane(press_grp, (ox, 2.0, 0.02), make_tiled_floor_mat("fl_press", "DCE2EC", "B4BECC", rough=0.20, coat=0.45, scale=4.0), size=28)
    box((ox, 5.2, 3.8), (14.5, 0.35, 7.8), M["press_white"], 0.02, press_grp)
    # Decorative bold architectural navy & crimson header bars (no text!)
    box((ox, 4.98, 4.9), (12.0, 0.14, 0.42), M["press_navy"], 0.02, press_grp)
    box((ox, 4.98, 4.52), (12.0, 0.14, 0.18), M["press_red"], 0.02, press_grp)
    for sx in (-4.8, -2.4, 0.0, 2.4, 4.8):
        box((ox + sx, 5.0, 3.6), (0.08, 0.08, 7.2), M["metal_bright"], 0.01, press_grp)
    # Overhead steel lighting truss + glowing stage lamps
    box((ox, 1.8, 5.6), (11.0, 0.32, 0.32), M["metal_dark"], 0.03, press_grp)
    for sx in (-3.0, 0.0, 3.0):
        box((ox + sx, 1.8, 5.28), (0.9, 0.35, 0.24), M["lantern_e"], 0.02, press_grp)
    # Empty metallic shield pedestal right of John Walker!
    cyl((ox + 1.15, -0.25, 0.58), 0.48, 1.16, M["metal_bright"], press_grp, seg=32, ol=ol)
    torus((ox + 1.15, -0.25, 1.18), 0.50, 0.06, M["metal_dark"], press_grp)
    # Massive Bold Glowing 3D Crimson RED X!
    red_x = empty("S6_RED_X", (ox, -1.25, 1.50), press_grp)
    box((ox, -1.25, 1.50), (2.75, 0.16, 0.38), M["red_e"], 0.04, red_x, rot=(0, 0.78, 0), ol=ol)
    box((ox, -1.25, 1.50), (2.75, 0.16, 0.38), M["red_e"], 0.04, red_x, rot=(0, -0.78, 0), ol=ol)

    # Shot 7: High-Tech Avengers Command War Room with 3 Curved Glowing Blue Holographic Walls!
    war_grp = empty("S7_WARROOM", (ox, 0, 0), g)
    box((ox, 6.8, 4.2), (18.0, 0.5, 8.8), M["war_wall"], 0.04, war_grp)
    for sx in (-6.5, -3.5, 0.0, 3.5, 6.5):
        box((ox + sx, 6.4, 4.2), (0.45, 0.65, 8.6), M["metal_dark"], 0.04, war_grp)
        box((ox + sx, 6.06, 4.2), (0.08, 0.08, 7.6), M["cyan_e"], 0.01, war_grp)
    for sx, sy, rotz in [(-3.6, 5.2, 0.24), (0.0, 5.8, 0.0), (3.6, 5.2, -0.24)]:
        box((ox + sx, sy, 3.2), (3.1, 0.12, 3.2), M["holo_blue"], 0.05, war_grp, rot=(0, 0, rotz))
        torus((ox + sx, sy - 0.12, 3.2), 0.92, 0.04, M["cyan_e"], war_grp, rot=(math.pi / 2, 0, rotz))
        torus((ox + sx, sy - 0.12, 3.2), 0.55, 0.03, M["cyan_e"], war_grp, rot=(0.4, 0, rotz))
    # Command tech desks flanking rear
    for sx in (-4.4, 4.4):
        box((ox + sx, 3.6, 0.55), (2.4, 1.0, 1.1), M["metal_dark"], 0.04, war_grp)
        box((ox + sx, 3.4, 1.15), (2.0, 0.6, 0.06), M["holo_blue"], 0.01, war_grp, rot=(0.22, 0, 0))

    return {"group": g, "press": press_grp, "red_x": red_x, "war": war_grp}

# ============================================================================
# ZONE 4 (X = 270): COSMOS — SACRED TIMELINE, CURVED 3D YGGDRASIL & BATTLEWORLD
# ============================================================================
def build_zone_cosmos(M):
    ox = ZONE_COSMOS
    g = empty("Z_COSMOS", (ox, 0, 0))

    rng = random.Random(828)
    for _ in range(110):
        ball((ox + rng.uniform(-18, 18), rng.uniform(5, 26), rng.uniform(-2, 16)), (0.07, 0.07, 0.07), M["chalk_white"], g, seg=6)

    # Shot 4: Luminous Multi-Strand 3D Sacred Timeline + Snapping Golden Branch + Shockwave Ring!
    tl_grp = empty("S4_TIMELINE", (ox, 0, 2.0), g)
    tube([(ox - 10, 0, 2.0), (ox - 3, 0.2, 2.1), (ox + 3, -0.2, 1.9), (ox + 10, 0, 2.0)], [0.18, 0.26, 0.26, 0.18], M["cyan_e"], tl_grp)
    tube([(ox - 10, 0.3, 1.85), (ox, -0.3, 2.15), (ox + 10, 0.3, 1.85)], [0.08, 0.12, 0.08], M["white_wave"], tl_grp)
    branch = empty("S4_BRANCH", (ox - 1.8, 0, 2.0), tl_grp)
    tube([(ox - 1.8, 0, 2.0), (ox + 0.5, 0, 3.2), (ox + 3.2, 0, 4.2)], [0.15, 0.11, 0.05], M["gold_e"], branch)
    tl_ring = empty("S4_RING", (ox, 0, 2.0), tl_grp)
    torus((ox, 0, 2.0), 1.4, 0.08, M["gold_e"], tl_ring, rot=(0, math.pi / 2, 0))

    # Shots 8, 16b, 16c: Stepped Obsidian Platform, Jagged Throne & 16 Organic Twisted 3D Yggdrasil Branches!
    ygg_grp = empty("S8_YGGDRASIL", (ox, 0, 0), g)
    cyl((ox, 0.8, -0.22), 5.4, 0.44, M["obsidian"], ygg_grp, seg=10)
    torus((ox, 0.8, 0.02), 5.2, 0.06, M["emerald_e"], ygg_grp)
    cyl((ox, 1.2, 0.14), 2.8, 0.28, M["obsidian"], ygg_grp, seg=8)
    # Jagged Obsidian God-of-Stories Throne
    box((ox + 1.05, 1.15, 0.45), (1.55, 1.25, 0.90), M["obsidian"], 0.05, ygg_grp)
    box((ox + 1.05, 1.65, 1.95), (1.70, 0.36, 3.10), M["obsidian"], 0.06, ygg_grp)
    for sx, zh in [(-0.75, 3.8), (0.0, 4.35), (0.75, 3.8)]:
        cone((ox + 1.05 + sx, 1.68, zh), 0.28, 0.03, 1.6, M["obsidian"], ygg_grp, seg=5)

    # Organic twisted S-curve 3D Yggdrasil trunk & lush branching canopy (NO straight spikes!)
    for i in range(12):
        a = math.tau * i / 12
        r1 = 0.75 + (i % 2) * 0.25
        r2 = 2.6 + (i % 3) * 0.7
        r3 = 5.4 + (i % 3) * 1.1
        m_br = M["emerald_e"] if i % 2 == 0 else M["gold_e"]
        tube([
            (ox + math.cos(a) * 0.45,        2.6 + math.sin(a) * 0.35,        0.0),
            (ox + math.cos(a + 0.55) * r1,   2.8 + math.sin(a + 0.55) * 0.65, 2.8),
            (ox + math.cos(a + 1.10) * r2,   3.1 + math.sin(a + 1.10) * 1.25, 5.6 + (i % 2) * 0.6),
            (ox + math.cos(a + 1.45) * r3,   3.4 + math.sin(a + 1.45) * 1.80, 8.6 + (i % 3) * 0.9),
        ], [0.16, 0.13, 0.09, 0.03], m_br, ygg_grp)
        # Twisting outer sub-tendril
        tube([
            (ox + math.cos(a + 1.10) * r2,   3.1 + math.sin(a + 1.10) * 1.25, 5.6 + (i % 2) * 0.6),
            (ox + math.cos(a + 0.20) * (r3 * 0.95), 3.3 + math.sin(a + 0.20) * 1.6, 7.2),
        ], [0.08, 0.025], M["emerald_e"], ygg_grp)

    # Radiant Golden-Green WORLD HEART Orb (Shot 16c!)
    world_heart = empty("WORLD_HEART", (ox, -0.2, 1.45), g)
    ball((ox, -0.2, 1.45), (0.30, 0.30, 0.30), M["emerald_e"], world_heart, seg=24)
    torus((ox, -0.2, 1.45), 0.42, 0.032, M["gold_e"], world_heart, rot=(0.6, 0.4, 0))
    torus((ox, -0.2, 1.45), 0.48, 0.025, M["emerald_e"], world_heart, rot=(-0.5, 0.9, 0.4))

    # Shot 18b: Glowing Battleworld Planet Core + 14 Textured 3D Landmass Puzzle Chunks!
    bw_grp = empty("S18B_BATTLEWORLD", (ox, 0, 1.7), g)
    ball((ox, 0, 1.7), (2.0, 2.0, 2.0), M["emerald_e"], bw_grp, seg=32)
    bw_chunks = []
    for i in range(14):
        a = math.tau * i / 14
        elev = -0.65 + (i % 4) * 0.42
        ch = empty(f"bw_ch_{i}", (ox, 0, 1.7), bw_grp)
        box((ox, 0, 1.7), (1.35, 1.25, 0.62), M["planet_chunk"] if i % 2 == 0 else M["stone_sun"], 0.08, ch, rot=(elev, a, i * 0.4))
        bw_chunks.append((ch, a, elev))

    return {
        "group": g, "tl_grp": tl_grp, "branch": branch, "tl_ring": tl_ring,
        "ygg_grp": ygg_grp, "world_heart": world_heart,
        "bw_grp": bw_grp, "bw_chunks": bw_chunks,
    }

# ============================================================================
# ZONE 5 (X = 360): PEACEFUL LATVERIA SUNSET COURTYARD & CASTLE DOOM STORM
# ============================================================================
def build_zone_latveria(M):
    ox = ZONE_LATVERIA
    g = empty("Z_LATVERIA", (ox, 0, 0))
    ol = M["ol"]

    # Shot 10: Warm Sunlit Stone Courtyard with Classical Colonnade, Cypress Trees & Sunset Sun!
    court_grp = empty("S10_COURT", (ox, 0, 0), g)
    _floor_plane(court_grp, (ox, 2.0, 0.0), make_tiled_floor_mat("fl_latv", "C8986E", "825C40", rough=0.26, coat=0.35, scale=4.2))
    # Classical stone balustrade wall + 6 columns & entablature beam
    box((ox, 4.8, 0.60), (14.0, 0.45, 1.20), M["stone_sun"], 0.05, court_grp, ol=ol)
    for sx in (-5.2, -3.2, -1.4, 1.4, 3.2, 5.2):
        cyl((ox + sx, 4.8, 2.8), 0.28, 5.2, M["stone_sun"], court_grp, seg=20, ol=ol)
        box((ox + sx, 4.8, 5.45), (0.76, 0.76, 0.28), M["stone_sun"], 0.03, court_grp)
    box((ox, 4.8, 5.82), (12.8, 0.85, 0.56), M["stone_sun"], 0.06, court_grp, ol=ol)
    # 8 Tall Mediterranean 3D Cypress Trees + Rolling Sunset Hills + Glowing Golden Sun!
    for tx, ty, th in [(-6.2, 8.2, 5.8), (-4.4, 9.6, 5.0), (-2.6, 11.2, 4.6), (2.8, 10.8, 4.8), (4.6, 9.2, 5.6), (6.4, 8.0, 6.2)]:
        cyl((ox + tx, ty, th * 0.16), 0.14, th * 0.35, M["trunk"], court_grp, seg=8)
        cone((ox + tx, ty, th * 0.56), 0.68, 0.08, th * 0.82, M["tree_dark"], court_grp, seg=12)
    for hx, hy, hr, hh in [(-9, 22, 10, 5.5), (0, 26, 13, 6.2), (9, 22, 10, 5.8)]:
        ball((ox + hx, hy, 0.0), (hr, hr * 0.5, hh), M["stone_sun"], court_grp, seg=18)
    ball((ox + 1.4, 29.0, 7.6), (2.8, 2.8, 2.8), M["gold_e"], court_grp, seg=28)

    # Shot 15: Jagged Latverian Mountain Range + Multi-Tower Gothic Castle Doom + Forked 3D Emerald Lightning!
    castle_grp = empty("S15_CASTLE", (ox, 0, 0), g)
    for px, py, r, h in [(-7.5, 4.5, 5.8, 8.2), (-3.8, 5.5, 4.6, 6.8), (0.0, 2.8, 5.8, 8.6), (4.2, 5.4, 4.8, 7.0), (7.6, 4.6, 5.6, 8.0)]:
        cone((ox + px, py, h * 0.42 - 1.2), r, 0.25, h, M["stone_dark"], castle_grp, seg=6, ol=ol)
    # Multi-tower gothic Castle Doom Keep + Battlements + Glowing Emerald Lancet Windows!
    box((ox, 2.4, 6.8), (2.8, 2.2, 3.8), M["stone_dark"], 0.05, castle_grp, ol=ol)
    for sx, tw, th in [(-1.55, 0.52, 8.8), (-0.75, 0.42, 9.4), (0.0, 0.68, 10.6), (0.75, 0.42, 9.4), (1.55, 0.52, 8.8)]:
        cyl((ox + sx, 2.4, th - 1.8), tw, 3.6, M["stone_dark"], castle_grp, seg=12, ol=ol)
        cone((ox + sx, 2.4, th + 0.9), tw * 1.15, 0.04, 2.4, M["stone_dark"], castle_grp, seg=10)
    for wx, wz in [(-1.55, 7.2), (0.0, 7.6), (0.0, 6.3), (1.55, 7.2)]:
        box((ox + wx, 1.24, wz), (0.28, 0.12, 0.85), M["emerald_e"], 0.02, castle_grp)
    # Forked 3D Emerald Lightning Bolt splitting storm sky behind Castle Doom!
    bolt = empty("S15_BOLT", (ox, 5.6, 8.5), castle_grp)
    tube([(ox + 2.6, 5.6, 17.5), (ox + 0.6, 5.6, 12.2), (ox + 1.8, 5.6, 9.2), (ox - 0.6, 5.6, 4.8)], [0.24, 0.18, 0.14, 0.07], M["emerald_e"], bolt)
    tube([(ox + 0.6, 5.6, 12.2), (ox - 1.8, 5.6, 9.8), (ox - 2.6, 5.6, 7.4)], [0.14, 0.10, 0.04], M["emerald_e"], bolt)

    return {"group": g, "court": court_grp, "castle": castle_grp, "bolt": bolt}

# ============================================================================
# ZONE 6 (X = 450): DOOM'S CLUTTERED DARK LAB, PHYSICAL CHALKBOARD & RUINS
# ============================================================================
def build_zone_lab(M):
    ox = ZONE_LAB
    g = empty("Z_LAB", (ox, 0, 0))
    ol = M["ol"]

    _floor_plane(g, (ox, 2.0, 0.0), make_tiled_floor_mat("fl_lab", "1A2C30", "0C1618", rough=0.18, coat=0.45, scale=4.5))

    # Industrial Ribbed Lab Rear Wall, Hanging Caged Overhead Lamps & 4 Glowing Emerald Specimen Tubes!
    lab_room = empty("S13_LAB_ROOM", (ox, 0, 0), g)
    box((ox, 5.8, 4.2), (16.5, 0.55, 8.8), M["lab_wall"], 0.04, lab_room)
    for sx in (-5.5, -2.8, 2.8, 5.5):
        box((ox + sx, 5.4, 4.2), (0.42, 0.62, 8.6), M["metal_dark"], 0.04, lab_room)
    for lx in (-2.4, 2.4):
        cyl((ox + lx, 1.5, 5.4), 0.04, 2.0, M["metal_dark"], lab_room)
        cone((ox + lx, 1.5, 4.35), 0.52, 0.18, 0.42, M["metal_dark"], lab_room, seg=16)
        ball((ox + lx, 1.5, 4.18), (0.22, 0.22, 0.16), M["chalk_white"], lab_room, seg=14)
    # 4 Glowing Emerald Bubbling Lab Specimen Tubes flanking rear walls!
    for tx, ty in [(-4.4, 4.0), (-3.0, 4.6), (3.0, 4.6), (4.4, 4.0)]:
        cyl((ox + tx, ty, 0.25), 0.58, 0.50, M["metal_dark"], lab_room, seg=24)
        cyl((ox + tx, ty, 3.25), 0.58, 0.50, M["metal_dark"], lab_room, seg=24)
        cyl((ox + tx, ty, 1.75), 0.48, 2.60, M["lab_glass"], lab_room, seg=24)
        torus((ox + tx, ty, 0.52), 0.52, 0.04, M["emerald_e"], lab_room)
        torus((ox + tx, ty, 2.98), 0.52, 0.04, M["emerald_e"], lab_room)

    # Shot 12: Massive Wooden-Framed 3D Slate Chalkboard — ZERO OVERLAP BETWEEN 2.0024 AND 2.0023!
    board_grp = empty("S12_CHALKBOARD", (ox, 0.5, 2.20), g)
    box((ox, 0.58, 2.20), (4.60, 0.18, 2.75), M["wood_clap"], 0.04, board_grp, ol=ol)
    box((ox, 0.48, 2.20), (4.26, 0.12, 2.42), M["slate_board"], 0.02, board_grp)
    # Background chalk physics equations cleanly inside slate margins
    make_3d_text("E(828) = mc2 * dPsi / dt", (ox, 0.40, 3.00), 0.20, M["chalk_white"], board_grp)
    make_3d_text("PHASE LOCK: dPhi < 10^-4", (ox, 0.40, 1.48), 0.19, M["chalk_white"], board_grp)
    # Highlighted glowing RED "2.0024" on LEFT half
    make_3d_text("2.0024", (ox - 1.02, 0.39, 2.24), 0.44, M["red_e"], board_grp)
    # Sharp white slash over the '4' + glowing GREEN "2.0023" cleanly spaced on RIGHT half!
    slash_grp = empty("S12_SLASH", (ox, 0.37, 2.24), board_grp)
    box((ox - 0.32, 0.37, 2.24), (0.48, 0.05, 0.065), M["chalk_white"], 0.01, slash_grp, rot=(0, 0.68, 0))
    make_3d_text("2.0023", (ox + 1.02, 0.38, 2.24), 0.44, M["emerald_e"], slash_grp)

    # Shot 13 & 14a: Huge Crackling 3D Dimensional Portal Machine + Heavy Mechanical Lever!
    mach_grp = empty("S13_MACHINE", (ox, 2.8, 2.0), g)
    torus((ox, 3.1, 2.25), 2.15, 0.24, M["metal_bright"], mach_grp, rot=(math.pi / 2, 0, 0), ol=ol)
    torus((ox, 2.95, 2.25), 1.82, 0.09, M["cyan_e"], mach_grp, rot=(math.pi / 2, 0, 0))
    torus((ox, 2.90, 2.25), 1.52, 0.05, M["emerald_e"], mach_grp, rot=(math.pi / 2, 0, 0))
    for k in range(4):
        a = math.tau * k / 4 + 0.78
        box((ox + math.cos(a) * 2.15, 3.1, 2.25 + math.sin(a) * 2.15), (0.55, 0.55, 0.55), M["metal_dark"], 0.04, mach_grp, rot=(0, a, 0))
    box((ox + 1.85, 0.35, 0.62), (0.52, 0.52, 1.24), M["metal_dark"], 0.04, mach_grp, ol=ol)
    lever = empty("S13_LEVER", (ox + 1.85, 0.08, 1.15), mach_grp)
    box((ox + 1.85, 0.08, 1.52), (0.09, 0.09, 0.78), M["metal_bright"], 0.02, lever)
    ball((ox + 1.85, 0.08, 1.94), (0.14, 0.14, 0.14), M["red_e"], lever, seg=14)

    # Shot 14a: Erupting Green-White Explosion Sphere + 16 Flying Shattered Lab Glass Shards!
    exp_orb = empty("S14A_EXP", (ox, 1.8, 1.9), g)
    ball((ox, 1.8, 1.9), (1.0, 1.0, 1.0), M["emerald_e"], exp_orb, seg=28)
    torus((ox, 1.8, 1.9), 1.35, 0.14, M["white_wave"], exp_orb, rot=(math.pi / 2, 0, 0))
    for i in range(16):
        a = math.tau * i / 16
        cone((ox + math.cos(a) * 1.4, 1.2, 1.9 + math.sin(a) * 1.4), 0.14, 0.02, 0.42, M["white_wave"], exp_orb, rot=(a, i * 0.5, a), seg=4)

    # Shot 14b: Smoldering Ruined Masonry Walls + Glowing Orange Ember Floor Cracks!
    ruins_grp = empty("S14B_RUINS", (ox, 0, 0), g)
    for rx, ry, rw, rh in [(-2.6, 2.4, 1.6, 2.8), (2.6, 2.2, 1.8, 3.2), (-1.4, 4.2, 1.4, 1.8), (1.5, 4.0, 1.5, 2.1)]:
        box((ox + rx, ry, rh * 0.45), (rw, 0.9, rh), M["stone_dark"], 0.08, ruins_grp, rot=(0.12, 0.18 if rx > 0 else -0.18, 0.25))
        ball((ox + rx * 0.8, ry - 0.6, 0.15), (0.32, 0.32, 0.12), M["ember_e"], ruins_grp, seg=10)

    # Shot 16a: Green Doom Disintegration Beam + Scorched 3D Miniature Kang Helmet!
    kang_vfx = empty("S16A_VFX", (ox, 0, 0), g)
    tube([(ox - 0.65, -0.15, 1.38), (ox + 0.35, -0.15, 1.42), (ox + 1.35, -0.15, 1.38)], [0.10, 0.20, 0.32], M["emerald_e"], kang_vfx)
    kang_helm = empty("S16A_HELM", (ox + 0.95, -0.95, 0.24), kang_vfx)
    ball((ox + 0.95, -0.95, 0.24), (0.28, 0.28, 0.26), M["kang_purple"], kang_helm, seg=20, ol=ol)
    ball((ox + 0.95, -1.16, 0.24), (0.20, 0.08, 0.18), M["kang_blue"], kang_helm, seg=16)

    # Shot 17: Flickering Glowing Orange Wireframe TVA Keycard!
    keycard = empty("S17_KEYCARD", (ox + 0.42, -0.55, 1.42), g)
    box((ox + 0.42, -0.55, 1.42), (0.44, 0.03, 0.28), M["orange_tva"], 0.02, keycard, rot=(0.25, 0, 0.15))

    return {
        "group": g, "lab_room": lab_room, "board": board_grp, "slash": slash_grp,
        "mach": mach_grp, "lever": lever, "exp_orb": exp_orb,
        "ruins": ruins_grp, "kang_vfx": kang_vfx, "kang_helm": kang_helm, "keycard": keycard,
    }

# ============================================================================
# ZONE 7 (X = 540): GRAND WHITE MARBLE BATTLEWORLD THRONE & SPLIT FINALE
# ============================================================================
def build_zone_throne(M):
    ox = ZONE_THRONE
    g = empty("Z_THRONE", (ox, 0, 0))
    ol = M["ol"]

    # Mirror-Polished White-and-Gold Marble Hall Floor!
    _floor_plane(g, (ox, 2.0, 0.0), make_tiled_floor_mat("fl_marble", "EAEFF7", "D4B254", rough=0.12, coat=0.65, scale=4.0))

    # Shot 19: Grand White Marble Battleworld Throne Room (8 Fluted Gold-Trimmed Columns + Stepped Dais + Throne!)
    throne_grp = empty("S19_THRONE_HALL", (ox, 0, 0), g)
    box((ox, 8.8, 4.8), (18.0, 0.5, 10.0), M["marble_white"], 0.04, throne_grp)
    # Grand stepped marble throne dais
    box((ox, 4.2, 0.35), (6.4, 4.8, 0.70), M["marble_white"], 0.06, throne_grp, ol=ol)
    box((ox, 4.5, 0.95), (5.4, 4.0, 0.65), M["marble_white"], 0.06, throne_grp, ol=ol)
    box((ox, 4.8, 1.55), (4.4, 3.2, 0.65), M["marble_white"], 0.06, throne_grp, ol=ol)
    # Golden step trim inlays
    for sy, sz in [(1.82, 0.68), (2.52, 1.26), (3.22, 1.86)]:
        box((ox, sy, sz), (5.4, 0.08, 0.08), M["gold"], 0.01, throne_grp)
    # Monumental Gilded God Emperor Throne
    box((ox, 4.4, 2.25), (1.75, 1.35, 0.85), M["marble_white"], 0.06, throne_grp, ol=ol)
    box((ox, 5.0, 3.85), (2.05, 0.42, 3.40), M["marble_white"], 0.08, throne_grp, ol=ol)
    box((ox, 4.8, 3.85), (2.20, 0.16, 3.55), M["gold"], 0.04, throne_grp)

    # 8 Towering White Marble Columns with Ornate Gold Capitals & Bases!
    for sx in (-4.4, -2.8, 2.8, 4.4):
        for y in (1.0, 5.8):
            r = 0.44 if abs(sx) > 3.5 else 0.34
            cyl((ox + sx, y, 4.5), r, 9.0, M["marble_white"], throne_grp, seg=24, ol=ol)
            box((ox + sx, y, 0.30), (r * 2.5, r * 2.5, 0.55), M["gold"], 0.04, throne_grp)
            box((ox + sx, y, 7.60), (r * 2.5, r * 2.5, 0.45), M["gold"], 0.04, throne_grp)

    # Expanding White-Gold Memory Wipe Wave!
    wipe_ring = empty("S19_WIPE_WAVE", (ox, 0.0, 1.8), throne_grp)
    torus((ox, 0.0, 1.8), 1.8, 0.14, M["white_wave"], wipe_ring, rot=(math.pi / 2, 0, 0))
    torus((ox, 0.0, 1.8), 1.9, 0.05, M["gold_e"], wipe_ring, rot=(math.pi / 2, 0, 0))

    # Dropped 3D Vibranium Shield lying flat on the mirror marble floor beside Steve!
    drop_shield = empty("S19_DROP_SHIELD", (ox - 1.05, -0.65, 0.06), throne_grp)
    for rad, dep, m in [(0.58, 0.06, M["cap_red"]), (0.44, 0.07, M["press_white"]), (0.30, 0.08, M["cap_red"]), (0.18, 0.09, M["cap_navy"])]:
        cyl((ox - 1.05, -0.65, 0.06), rad, dep, m, drop_shield, seg=32)

    # Shot 20: Split-Screen Vertical Lightning Clash Backdrop (ZERO on-screen text!)
    split_grp = empty("S20_SPLIT", (ox, 0, 0), g)
    box((ox - 3.8, 3.6, 3.2), (7.6, 0.35, 8.5), M["split_left"], 0.0, split_grp)
    box((ox + 3.8, 3.6, 3.2), (7.6, 0.35, 8.5), M["split_right"], 0.0, split_grp)
    tube([(ox, -0.6, 0.0), (ox + 0.08, -0.6, 1.2), (ox - 0.10, -0.6, 2.2), (ox + 0.06, -0.6, 3.3), (ox, -0.6, 4.6)], [0.05, 0.07, 0.08, 0.07, 0.05], M["cyan_e"], split_grp)

    return {"group": g, "throne_grp": throne_grp, "wipe_ring": wipe_ring, "drop_shield": drop_shield, "split_grp": split_grp}
