"""High-Craft Blender 4.2 Cycles 3D Material, Lighting, and GcharCard3D Engine.
Combines marching_bridge.zip's crisp alpha-transparent `gchar` billboard cards (casting real
ray-traced shadows and receiving Cycles GI + rim lighting) with richly textured, sharp 3D sets.
"""
import math
import bpy
import bmesh
from mathutils import Vector

from gchar_sprites import render_gchar_png

def lin(h: str):
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)

def mat(name, col, col2=None, rough=0.45, metal=0.0, emit=0.0, coat=0.0, bump=0.18, bscale=16.0, trans=0.0, alpha=1.0, stretch=(1, 1, 1)):
    """Procedural Cycles PBR material with 2-tone noise color variation + micro-bump (NEVER flat plastic!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N = nt.nodes.new
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]

    def s(k, v):
        if k in b.inputs:
            b.inputs[k].default_value = v

    s("Base Color", lin(col))
    s("Roughness", rough)
    s("Metallic", metal)
    s("Coat Weight", coat)
    s("Coat Roughness", 0.12)
    if emit > 0.0:
        s("Emission Color", lin(col))
        s("Emission Strength", emit)
    if trans > 0.0:
        s("Transmission Weight", trans)
        s("IOR", 1.45)
    if alpha < 1.0:
        s("Alpha", alpha)

    if col2 is not None or bump > 0.0:
        tc = N("ShaderNodeTexCoord")
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        L(tc.outputs["Object"], mp.inputs["Vector"])
        nz = N("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = bscale
        nz.inputs["Detail"].default_value = 6.0
        nz.inputs["Roughness"].default_value = 0.62
        L(mp.outputs["Vector"], nz.inputs["Vector"])
        if col2 is not None:
            rmp = N("ShaderNodeValToRGB")
            rmp.color_ramp.elements[0].position = 0.36
            rmp.color_ramp.elements[0].color = lin(col2)
            rmp.color_ramp.elements[1].position = 0.66
            rmp.color_ramp.elements[1].color = lin(col)
            L(nz.outputs["Fac"], rmp.inputs["Fac"])
            L(rmp.outputs["Color"], b.inputs["Base Color"])
        if bump > 0.0:
            bu = N("ShaderNodeBump")
            bu.inputs["Strength"].default_value = bump
            bu.inputs["Distance"].default_value = 0.06
            L(nz.outputs["Fac"], bu.inputs["Height"])
            L(bu.outputs["Normal"], b.inputs["Normal"])
    return m

def make_tiled_floor_mat(name, col_tile, col_grout, rough=0.22, coat=0.45, scale=4.0, bump=0.14):
    """Crisp procedural brick/tile floor shader with glossy coat reflections and visible perspective grid!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N = nt.nodes.new
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.12

    tc = N("ShaderNodeTexCoord")
    br = N("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Mortar Smooth"].default_value = 0.12
    br.inputs["Color1"].default_value = lin(col_tile)
    br.inputs["Color2"].default_value = lin(col_tile)
    br.inputs["Mortar"].default_value = lin(col_grout)
    L(tc.outputs["Object"], br.inputs["Vector"])
    L(br.outputs["Color"], b.inputs["Base Color"])

    bu = N("ShaderNodeBump")
    bu.inputs["Strength"].default_value = bump
    bu.inputs["Distance"].default_value = 0.04
    L(br.outputs["Fac"], bu.inputs["Height"])
    L(bu.outputs["Normal"], b.inputs["Normal"])
    return m

def make_outline_mat():
    """Camera-ray-only inverted-hull outline for crisp cartoon-3D architecture (exact marching_bridge.zip!)."""
    m = bpy.data.materials.new("arch_outline")
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = lin("100B0C")
    nt.links.new(lp.outputs["Is Camera Ray"], inv.inputs[1])
    nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
    nt.links.new(inv.outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m

def finish(ob, m, parent=None, ol=None, ol_th=0.015):
    ob.data.materials.append(m)
    for f in ob.data.polygons:
        f.use_smooth = True
    if parent is not None:
        bpy.context.view_layer.update()
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    if ol is not None:
        ob.data.materials.append(ol)
        md = ob.modifiers.new("outline", "SOLIDIFY")
        md.thickness = ol_th
        md.offset = 1.0
        md.use_flip_normals = True
        md.material_offset = len(ob.data.materials) - 1
        md.use_rim = False
    return ob

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent is not None:
        bpy.context.view_layer.update()
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def box(loc, dim, m, bev=0.05, parent=None, rot=(0, 0, 0), ol=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    ob = bpy.context.object
    ob.scale = [d / 2.0 for d in dim]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev > 0:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = min(bev, min(dim) * 0.30)
        md.segments = 3
    return finish(ob, m, parent, ol)

def ball(loc, scale, m, parent=None, rot=(0, 0, 0), seg=28, ol=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(8, seg // 2), location=loc, rotation=rot)
    ob = bpy.context.object
    ob.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(ob, m, parent, ol)

def cyl(loc, r, depth, m, parent=None, rot=(0, 0, 0), seg=28, ol=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=depth, location=loc, rotation=rot)
    return finish(bpy.context.object, m, parent, ol)

def cone(loc, r1, r2, depth, m, parent=None, rot=(0, 0, 0), seg=12, ol=None):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    return finish(bpy.context.object, m, parent, ol)

def torus(loc, R, r, m, parent=None, rot=(0, 0, 0), scale=(1, 1, 1), ol=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.scale = scale
    return finish(ob, m, parent, ol)

def tube(pts, radii, m, parent=None, res=6, ol=None):
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, co, r in zip(sp.bezier_points, pts, radii):
        bp.co = co
        bp.radius = r
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target="MESH")
    return finish(bpy.context.object, m, parent, ol)

def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()

# ============================================================================
# GCHAR 3D BILLBOARD CARD SYSTEM (Real Cycles Shadows + Lighting + Crisp Ink!)
# ============================================================================
class GcharCard3D:
    """Places a crisp 2x-supersampled gchar character PNG on a bottom-anchored 3D quad
    with true Cycles alpha cutout transparency, receiving scene light & casting real floor shadows!
    """
    ASPECT = 768.0 / 992.0

    def __init__(self, name: str, height: float = 2.45, cache_dir: str = "/tmp/gchar_cache"):
        self.name = name
        self.height = height
        self.cache_dir = cache_dir
        self._last_path = ""

        w = height * self.ASPECT
        me = bpy.data.meshes.new(f"card_{name}")
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        # Upright quad facing -Y, bottom-center anchored at (0, 0, 0), top at z=height!
        v0 = bm.verts.new((-w * 0.5, 0.0, 0.0))
        v1 = bm.verts.new(( w * 0.5, 0.0, 0.0))
        v2 = bm.verts.new(( w * 0.5, 0.0, height))
        v3 = bm.verts.new((-w * 0.5, 0.0, height))
        face = bm.faces.new((v0, v1, v2, v3))
        for loop, uv in zip(face.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            loop[uv_layer].uv = uv
        bm.to_mesh(me)
        bm.free()

        self.obj = bpy.data.objects.new(f"GCHAR_{name}", me)
        bpy.context.scene.collection.objects.link(self.obj)

        # Clean Cycles Mix-Shader alpha cutout (Transparent BSDF + Principled BSDF driven by PNG Alpha!)
        m = bpy.data.materials.new(f"mat_gchar_{name}")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        N = nt.nodes.new
        L = nt.links.new

        out = N("ShaderNodeOutputMaterial")
        mix = N("ShaderNodeMixShader")
        tr  = N("ShaderNodeBsdfTransparent")
        bsdf = N("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.72
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.14
        # Slight self-illumination keeps gchar cel colors vivid & readable even in dark Storm/Lab shots!
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 0.24

        tex = N("ShaderNodeTexImage")
        tex.extension = "CLIP"
        self.tex_node = tex
        self.bsdf_node = bsdf

        L(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if "Emission Color" in bsdf.inputs:
            L(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        L(tex.outputs["Alpha"], mix.inputs["Fac"])
        L(tr.outputs["BSDF"], mix.inputs[1])
        L(bsdf.outputs["BSDF"], mix.inputs[2])
        L(mix.outputs["Shader"], out.inputs["Surface"])

        self.obj.data.materials.append(m)
        self.hide()

    def hide(self):
        self.obj.location = (0.0, -120.0, -60.0)
        self.obj.hide_render = True
        self.obj.hide_viewport = True

    def place(self, loc, cam_pos, hero: str, scale: float = 1.0, tilt_roll: float = 0.0, emit_boost: float = 0.24, **sprite_kw):
        png_path = render_gchar_png(self.cache_dir, hero=hero, **sprite_kw)
        if png_path != self._last_path:
            img = bpy.data.images.load(png_path, check_existing=True)
            img.colorspace_settings.name = "sRGB"
            self.tex_node.image = img
            self._last_path = png_path

        if "Emission Strength" in self.bsdf_node.inputs:
            self.bsdf_node.inputs["Emission Strength"].default_value = emit_boost

        self.obj.hide_render = False
        self.obj.hide_viewport = False
        self.obj.location = loc
        self.obj.scale = (scale, scale, scale)
        # Billboard cleanly toward camera yaw so 3D orbital cameras always see crisp gchar faces!
        yaw = math.atan2(cam_pos[0] - loc[0], -(cam_pos[1] - loc[1]))
        self.obj.rotation_euler = (0.0, tilt_roll, yaw)

# ============================================================================
# 14-MOOD CINEMATIC CYCLES LIGHTING & PROCEDURAL GRADIENT HDRI RIG
# ============================================================================
MOODS = {
    "porch":       dict(top="0A1024", hor="46303C", key="FFD6A6", fill="6A92E0", rim1="3AE8FF", rim2="FFAA55", bg_str=0.72, key_e=720, fill_e=220, r1_e=520, r2_e=340),
    "daylight":    dict(top="3886D8", hor="CBE8FF", key="FFF6E5", fill="A4D0FF", rim1="FFFFFF", rim2="FFE8BA", bg_str=1.25, key_e=900, fill_e=360, r1_e=540, r2_e=360),
    "press":       dict(top="DCE2EC", hor="F6F8FC", key="FFFFFF", fill="D4E0F0", rim1="FFFFFF", rim2="FF4452", bg_str=1.25, key_e=780, fill_e=380, r1_e=460, r2_e=300),
    "warroom":     dict(top="0A152C", hor="1C3E74", key="FFF0DC", fill="60AEFF", rim1="38DEFF", rim2="6CB8FF", bg_str=0.82, key_e=760, fill_e=260, r1_e=620, r2_e=380),
    "space":       dict(top="040614", hor="16143E", key="FFEAD4", fill="7082D4", rim1="35E4FF", rim2="FFD255", bg_str=0.65, key_e=720, fill_e=220, r1_e=640, r2_e=420),
    "yggdrasil":   dict(top="04140E", hor="0E482C", key="EBFFF2", fill="48B884", rim1="28FF78", rim2="FFD255", bg_str=0.78, key_e=720, fill_e=240, r1_e=720, r2_e=440),
    "sunset":      dict(top="564292", hor="FA9E72", key="FFD6A4", fill="96AEFF", rim1="FF7AA2", rim2="FFCC6C", bg_str=1.05, key_e=840, fill_e=280, r1_e=640, r2_e=360),
    "dark_mask":   dict(top="030508", hor="0A120E", key="DCFAE4", fill="441C22", rim1="28FF78", rim2="FF2A36", bg_str=0.28, key_e=480, fill_e=180, r1_e=760, r2_e=520),
    "lab":         dict(top="071A1E", hor="124E48", key="F2FFF6", fill="58B0FF", rim1="35FFB0", rim2="FF5252", bg_str=0.75, key_e=720, fill_e=240, r1_e=620, r2_e=380),
    "ruins":       dict(top="160908", hor="682414", key="FFB472", fill="72382C", rim1="FF5418", rim2="FFA840", bg_str=0.72, key_e=720, fill_e=220, r1_e=700, r2_e=400),
    "storm":       dict(top="080E18", hor="14342A", key="CCE8FF", fill="36546C", rim1="28FF78", rim2="68C8FF", bg_str=0.72, key_e=680, fill_e=240, r1_e=780, r2_e=420),
    "incursion":   dict(top="24080A", hor="9E2218", key="FFC090", fill="983C3C", rim1="FF3822", rim2="FF9248", bg_str=0.88, key_e=760, fill_e=260, r1_e=680, r2_e=420),
    "battleworld": dict(top="E0E8F4", hor="FCF8F0", key="FFF9EE", fill="CEE0FF", rim1="FFE8A8", rim2="FFFFFF", bg_str=1.22, key_e=820, fill_e=340, r1_e=540, r2_e=380),
    "split":       dict(top="0A1224", hor="18283C", key="F2F8FF", fill="609EEB", rim1="28FF78", rim2="38C8FF", bg_str=0.68, key_e=720, fill_e=260, r1_e=680, r2_e=680),
}

def build_studio_light_rig():
    S = bpy.context.scene
    W = bpy.data.worlds.new("CinemaWorld")
    S.world = W
    W.use_nodes = True
    nt = W.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], rmp.inputs["Fac"])
    rmp.color_ramp.elements[0].position = 0.0
    rmp.color_ramp.elements[1].position = 0.38
    nt.links.new(rmp.outputs[0], bg.inputs["Color"])

    rig = empty("STUDIO_LIGHT_RIG", (0, 0, 0))
    def make_area(name, loc, size, tgt=(0, 0, 1.8)):
        l = bpy.data.lights.new(name, "AREA")
        l.size = size
        ob = bpy.data.objects.new(name, l)
        S.collection.objects.link(ob)
        ob.location = loc
        aim(ob, tgt)
        ob.parent = rig
        return ob

    lights = {
        "rig": rig, "bg": bg, "rmp": rmp,
        "key":  make_area("L_key",  (-4.5, -5.8, 6.2), 3.8),
        "fill": make_area("L_fill", ( 5.2, -3.6, 2.8), 4.6),
        "rim1": make_area("L_rim1", ( 4.0,  4.2, 5.4), 1.8),
        "rim2": make_area("L_rim2", (-4.0,  3.8, 3.8), 1.6),
    }

    pl = bpy.data.lights.new("L_accent", "POINT")
    pl.shadow_soft_size = 0.65
    pl.energy = 0.0
    po = bpy.data.objects.new("L_accent", pl)
    S.collection.objects.link(po)
    lights["accent"] = po
    return lights

def apply_mood(lights, mood_name: str, zone_loc=(0, 0, 0)):
    cfg = MOODS[mood_name]
    lights["rig"].location = zone_loc
    lights["rmp"].color_ramp.elements[0].color = lin(cfg["hor"])
    lights["rmp"].color_ramp.elements[1].color = lin(cfg["top"])
    lights["bg"].inputs["Strength"].default_value = cfg["bg_str"]
    lights["key"].data.color = lin(cfg["key"])[:3];  lights["key"].data.energy = cfg["key_e"]
    lights["fill"].data.color = lin(cfg["fill"])[:3]; lights["fill"].data.energy = cfg["fill_e"]
    lights["rim1"].data.color = lin(cfg["rim1"])[:3]; lights["rim1"].data.energy = cfg["r1_e"]
    lights["rim2"].data.color = lin(cfg["rim2"])[:3]; lights["rim2"].data.energy = cfg["r2_e"]
    lights["accent"].data.energy = 0.0
