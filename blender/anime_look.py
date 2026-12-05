"""أسلوب «أنمي»: تحويل مشهد Cycles إلى تظليل خلوي (cel) بخطوط حبر.

كل مادة Principled تُستبدل بـ: Toon BSDF (ظلّ حادّ بلا تدرّج) + إضاءة محيطة مسطّحة من نفس اللون،
فيصير الجانب المظلم لوناً واحداً ثابتاً كما في الرسم اليدوي؛ ولمعة Glossy Toon حادّة للشعر والعيون.
وخطوط Freestyle سوداء بسماكة متغيّرة، وسماء أنمي متدرّجة.
"""
import bpy


def _toonify(m, ambient=0.66, gloss=0.0, flat=0.0):
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if not b or not out:
        return
    col_in = b.inputs["Base Color"]
    emit_strength = b.inputs["Emission Strength"].default_value
    # مصدر اللون: الرابط الداخل (تدرّج/ضجيج) أو اللون الثابت
    src = col_in.links[0].from_socket if col_in.links else None
    rgb = None
    if src is None:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = col_in.default_value
        src = rgb.outputs[0]
    if flat > 0:
        # لون مسطّح واحد بلا ظلّ حادّ (للبشرة: لا ينقسم الوجه إلى لونين)
        amb = nt.nodes.new("ShaderNodeEmission")
        amb.inputs["Strength"].default_value = flat
        nt.links.new(src, amb.inputs["Color"])
        for n in list(nt.nodes):
            if n.type == "BUMP":
                nt.nodes.remove(n)
        nt.links.new(amb.outputs[0], out.inputs["Surface"])
        return
    toon = nt.nodes.new("ShaderNodeBsdfToon")
    toon.component = "DIFFUSE"
    toon.inputs["Size"].default_value = 0.62
    toon.inputs["Smooth"].default_value = 0.03
    nt.links.new(src, toon.inputs["Color"])
    amb = nt.nodes.new("ShaderNodeEmission")
    amb.inputs["Strength"].default_value = ambient + (emit_strength if emit_strength > 0.05 else 0)
    nt.links.new(src, amb.inputs["Color"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(toon.outputs[0], add.inputs[0])
    nt.links.new(amb.outputs[0], add.inputs[1])
    last = add
    if gloss > 0:
        g = nt.nodes.new("ShaderNodeBsdfToon")
        g.component = "GLOSSY"
        g.inputs["Size"].default_value = 0.08
        g.inputs["Smooth"].default_value = 0.0
        g.inputs["Color"].default_value = (gloss, gloss, gloss, 1)
        add2 = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(add.outputs[0], add2.inputs[0])
        nt.links.new(g.outputs[0], add2.inputs[1])
        last = add2
    # إزالة النتوءات (bump): الأنمي سطح مسطّح
    for n in list(nt.nodes):
        if n.type == "BUMP":
            nt.nodes.remove(n)
    nt.links.new(last.outputs[0], out.inputs["Surface"])


def animeify(scene, line=2.0, sun=1.15, gloss_keys=("iris", "pupil", "eye_", "ball"), flat_keys=("skin",), flat=1.12):
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        if any(k in m.name for k in flat_keys):
            _toonify(m, flat=flat)
            continue
        g = 0.35 if any(k in m.name for k in gloss_keys) else 0.0
        _toonify(m, gloss=g)
    # الخطوط: Freestyle (يعمل مع Cycles على المعالج)
    r = scene.render
    r.use_freestyle = True
    r.line_thickness_mode = "ABSOLUTE"
    r.line_thickness = line
    vl = scene.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = 2.4
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("ink")
    ls.select_by_visibility = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = False
    ls.select_contour = True
    ls.select_external_contour = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("ink")
    sty = ls.linestyle
    sty.color = (0.07, 0.04, 0.03)
    sty.thickness = line
    sty.thickness_position = "CENTER"
    # سماكة متغيّرة على طول الخط (ريشة)
    if not any(mod.type == "ALONG_STROKE" for mod in sty.thickness_modifiers):
        mod = sty.thickness_modifiers.new("taper", "ALONG_STROKE")
        mod.mapping = "CURVE"
        c = mod.curve
        c.curves[0].points[0].location = (0, 0.35)
        c.curves[0].points[-1].location = (1, 0.35)
        c.curves[0].points.new(0.5, 1.0)
        c.update()
    # إضاءة الأنمي: شمس واحدة حادّة فقط (الظلّ = اللون المحيط)، والسماء تُرى ولا تُضيء
    suns = sorted([o for o in scene.objects if o.type == "LIGHT"], key=lambda o: -o.data.energy)
    for i, o in enumerate(suns):
        o.data.energy = sun if i == 0 else 0.0
        if i == 0:
            o.data.angle = 0.02
    w = scene.world
    if w and w.use_nodes:
        wn = w.node_tree
        wout = next(n for n in wn.nodes if n.type == "OUTPUT_WORLD")
        src = wout.inputs["Surface"].links[0].from_socket
        lp = wn.nodes.new("ShaderNodeLightPath")
        mix = wn.nodes.new("ShaderNodeMixShader")
        dark = wn.nodes.new("ShaderNodeBackground")
        dark.inputs["Strength"].default_value = 0.0
        wn.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
        wn.links.new(dark.outputs[0], mix.inputs[1])
        wn.links.new(src, mix.inputs[2])
        wn.links.new(mix.outputs[0], wout.inputs["Surface"])
    # ارتداد ضوء واحد فقط: الظلّ لون مسطّح لا رمادي متدرّج
    cy = scene.cycles
    cy.diffuse_bounces = 0
    cy.glossy_bounces = 1
    cy.max_bounces = 2
