"""شخصيات «وليمة القمل»: قمل لطيف بمظهر مجسّم (تدرّجات دائرية + لمعة + ظل)، غير مقزّز.
كل شخصية تُرسم حول نقطة القدمين (0,0) ونحو الأعلى سالب y."""
import math

DEFS = {}


def grad(col, name=None, hi=0.45, lo=0.35):
    """تدرّج دائري يعطي إحساس الكرة: فاتح أعلى اليسار، داكن عند الحافة."""
    gid = name or "g" + col.strip("#")
    if gid not in DEFS:
        DEFS[gid] = (f'<radialGradient id="{gid}" cx="0.36" cy="0.3" r="0.75">'
                     f'<stop offset="0" stop-color="{mixc(col, "#FFFFFF", hi)}"/>'
                     f'<stop offset="0.55" stop-color="{col}"/>'
                     f'<stop offset="1" stop-color="{mixc(col, "#2A1A30", lo)}"/></radialGradient>')
    return f"url(#{gid})"


def lgrad(c1, c2, name, vertical=True):
    if name not in DEFS:
        x2, y2 = ("0", "1") if vertical else ("1", "0")
        DEFS[name] = (f'<linearGradient id="{name}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
                      f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
    return f"url(#{name})"


def defs():
    return "<defs>" + "".join(DEFS.values()) + "</defs>"


def mixc(a, b, u):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * u):02X}" for x, y in zip(a, b))


INK = "#3B2238"
KINDS = {
    #          لون الجسم    حجم   عرض
    "leader": ("#E9A55A", 1.15, 1.0),
    "chef":   ("#F2B27A", 1.0, 1.0),
    "fat":    ("#F49AA6", 1.15, 1.45),
    "snob":   ("#B9A2E8", 1.05, 0.92),
    "drum":   ("#7FD3B5", 0.95, 1.0),
    "horn":   ("#F7C948", 0.95, 1.0),
    "kid":    ("#8EC5F5", 0.8, 1.0),
    "guest":  ("#F0A36B", 0.95, 1.0),
}


def limb(x1, y1, x2, y2, col, w=11, bend=0.0):
    mx, my = (x1 + x2) / 2 - (y2 - y1) * bend, (y1 + y2) / 2 + (x2 - x1) * bend
    return (f'<path d="M{x1:.1f},{y1:.1f} Q{mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" '
            f'stroke-width="{w}" stroke-linecap="round"/>'
            f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{w * 0.72:.1f}" fill="{mixc(col, "#000000", 0.08)}"/>')


def eyes(expr, t, look=(0.0, 0.0)):
    o = ""
    lx, ly = look
    blink = (t * 0.37) % 4 < 0.12
    for s in (-1, 1):
        cx, cy = 21 * s, -108
        if expr == "sleep":
            o += f'<path d="M{cx - 12},{cy} Q{cx},{cy + 10} {cx + 12},{cy}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
            continue
        if expr in ("happy", "laugh"):
            o += f'<path d="M{cx - 12},{cy + 4} Q{cx},{cy - 12} {cx + 12},{cy + 4}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
            continue
        if expr == "dizzy":
            o += f'<ellipse cx="{cx}" cy="{cy}" rx="16" ry="19" fill="#FFF"/>'
            sp = " ".join(f"{cx + r * math.cos(a + t * 9):.1f},{cy + r * math.sin(a + t * 9):.1f}"
                          for a, r in ((k * 0.5, 1 + k * 0.55) for k in range(22)))
            o += f'<polyline points="{sp}" fill="none" stroke="{INK}" stroke-width="2.6"/>'
            continue
        ry = 3 if blink and expr not in ("shock", "scared") else (23 if expr in ("shock", "scared") else 19)
        o += f'<ellipse cx="{cx}" cy="{cy}" rx="16" ry="{ry}" fill="#FFF" stroke="{INK}" stroke-width="2.2"/>'
        if ry > 4:
            pr = 6 if expr in ("shock", "scared") else 9
            o += f'<circle cx="{cx + lx * 5:.1f}" cy="{cy + 2 + ly * 6:.1f}" r="{pr}" fill="{INK}"/>'
            o += f'<circle cx="{cx + lx * 5 - 3:.1f}" cy="{cy - 3 + ly * 6:.1f}" r="{pr * 0.38:.1f}" fill="#FFF"/>'
        if expr == "smug":
            o += f'<path d="M{cx - 17},{cy - 6} L{cx + 17},{cy - 2}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
        if expr == "angry":
            o += f'<path d="M{cx - 15},{cy - 22 - 6 * s} L{cx + 15},{cy - 22 + 6 * s}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    return o


def mouth(expr, t):
    y = -80
    if expr in ("laugh", "shout", "shock", "scared"):
        h = {"laugh": 16, "shout": 20, "shock": 14, "scared": 12}[expr] * (1 + 0.15 * math.sin(t * 30) if expr == "laugh" else 1)
        w = 10 if expr in ("shock", "scared") else 16
        return (f'<ellipse cx="0" cy="{y + 2}" rx="{w}" ry="{h / 2 + 2:.1f}" fill="#7A2340" stroke="{INK}" stroke-width="2.5"/>'
                f'<ellipse cx="0" cy="{y + h / 4 + 3:.1f}" rx="{w * 0.55:.1f}" ry="{h / 5:.1f}" fill="#F27A8A"/>')
    if expr == "sleep":
        return f'<ellipse cx="0" cy="{y}" rx="6" ry="{5 + 2 * math.sin(t * 2):.1f}" fill="#7A2340"/>'
    if expr == "smug":
        return f'<path d="M-10,{y} Q4,{y + 6} 14,{y - 5}" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
    if expr == "dizzy":
        return f'<path d="M-14,{y} q7,-7 14,0 q7,7 14,0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
    if expr == "angry":
        return f'<path d="M-12,{y + 4} Q0,{y - 4} 12,{y + 4}" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
    return f'<path d="M-14,{y - 3} Q0,{y + 12} 14,{y - 3}" fill="#7A2340" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'


def louse(kind, t=0.0, expr="happy", arms=(0.0, 0.0), dance=0.0, squash=0.0, look=(0.0, 0.0), hat=None, prop=None, ph=0.0):
    """arms: زاوية رفع الذراعين (0 أسفل، 1 فوق الرأس). dance: هزّ الجسم. squash: انضغاط/تمدّد."""
    col, k, wide = KINDS[kind]
    dark = mixc(col, "#2A1A30", 0.3)
    bob = math.sin(t * 9 + ph) * 6 * dance
    sway = math.sin(t * 4.5 + ph) * 9 * dance
    sx, sy = wide * (1 + 0.12 * squash), 1 - 0.12 * squash
    o = f'<g transform="scale({k:.3f})">'
    o += f'<ellipse cx="0" cy="2" rx="{62 * wide:.0f}" ry="12" fill="#000" opacity="0.22"/>'
    o += f'<g transform="translate(0,{-abs(bob):.1f}) rotate({sway:.1f} 0 0) scale({sx:.3f},{sy:.3f})">'
    # أقدام + أرجل وسطى قصيرة
    fk = math.sin(t * 9 + ph) * 8 * dance
    for s in (-1, 1):
        o += limb(26 * s, -22, 38 * s + fk * s, -2, dark, 12, 0.15 * s)
        o += limb(48 * s, -48, 70 * s, -34 + fk * 0.5, dark, 10, -0.2 * s)
    # البطن
    o += f'<ellipse cx="0" cy="-52" rx="56" ry="54" fill="{grad(col)}"/>'
    for yy in (-34, -18):
        o += f'<path d="M-40,{yy - 14} Q0,{yy} 40,{yy - 14}" fill="none" stroke="{dark}" stroke-width="3" opacity="0.35" stroke-linecap="round"/>'
    o += f'<ellipse cx="-20" cy="-78" rx="16" ry="9" fill="#FFF" opacity="0.35" transform="rotate(-25 -20 -78)"/>'
    # الذراعان (الزوج الأمامي)
    for i, s in enumerate((-1, 1)):
        a = arms[i]
        ang = math.radians(25 + 145 * a)
        hx, hy = 44 * s + 48 * math.sin(ang) * s, -72 + 48 * math.cos(ang)
        o += limb(44 * s, -72, hx, hy, dark, 11, 0.25 * s)
    # الرأس
    o += f'<circle cx="0" cy="-104" r="47" fill="{grad(col, "h" + col.strip("#"), 0.55, 0.3)}"/>'
    o += f'<ellipse cx="-18" cy="-128" rx="13" ry="7" fill="#FFF" opacity="0.5" transform="rotate(-30 -18 -128)"/>'
    # قرنا الاستشعار
    for s in (-1, 1):
        w = math.sin(t * 6 + ph + s) * 6
        o += (f'<path d="M{12 * s},-146 Q{24 * s + w},-176 {30 * s + w},-188" fill="none" stroke="{dark}" stroke-width="5" stroke-linecap="round"/>'
              f'<circle cx="{30 * s + w:.1f}" cy="-188" r="7" fill="{grad(col)}"/>')
    o += f'<ellipse cx="-34" cy="-90" rx="9" ry="6" fill="#FF7E8E" opacity="0.5"/><ellipse cx="34" cy="-90" rx="9" ry="6" fill="#FF7E8E" opacity="0.5"/>'
    o += eyes(expr, t, look) + mouth(expr, t)
    o += accessories(kind, hat, t)
    o += "</g></g>"
    return o


def party_hat(col, t):
    return (f'<g transform="translate(14,-146) rotate(14)"><path d="M-22,0 L0,-62 L22,0 Z" fill="{grad(col)}"/>'
            f'<path d="M-15,-20 L15,-20 M-8,-40 L8,-40" stroke="#FFF" stroke-width="5" opacity="0.8"/>'
            f'<circle cx="0" cy="-64" r="8" fill="#FFF"/></g>')


def accessories(kind, hat, t):
    o = ""
    if kind == "leader":
        o += ('<path d="M-30,-146 L-34,-178 L-16,-160 L0,-186 L16,-160 L34,-178 L30,-146 Z" fill="url(#gold)" stroke="#A8711C" stroke-width="2"/>'
              '<circle cx="0" cy="-170" r="5" fill="#E8435A"/>')
        o += '<path d="M-26,-84 q13,-12 26,0 q13,-12 26,0 q-13,8 -26,2 q-13,6 -26,-2 Z" fill="#6B3B22"/>'
        if "gold" not in DEFS:
            grad("#F4C440", "gold", 0.6, 0.25)
    elif kind == "chef":
        o += ('<g><rect x="-26" y="-160" width="52" height="16" rx="4" fill="url(#chefw)"/>'
              '<circle cx="-20" cy="-170" r="17" fill="url(#chefw)"/><circle cx="0" cy="-180" r="20" fill="url(#chefw)"/>'
              '<circle cx="20" cy="-170" r="17" fill="url(#chefw)"/></g>')
        grad("#F4F1EA", "chefw", 0.7, 0.2)
    elif kind == "snob":
        o += (f'<g><rect x="-22" y="-210" width="44" height="54" rx="4" fill="{grad("#2E2440")}"/>'
              f'<rect x="-36" y="-160" width="72" height="9" rx="4" fill="#2E2440"/>'
              f'<rect x="-22" y="-172" width="44" height="8" fill="#C8414F"/></g>'
              f'<circle cx="21" cy="-108" r="20" fill="none" stroke="#D8A93A" stroke-width="3.5"/>'
              f'<path d="M41,-108 q6,30 -2,52" fill="none" stroke="#D8A93A" stroke-width="1.8"/>'
              f'<path d="M-20,-50 L0,-34 L20,-50 L0,-62 Z" fill="#C8414F"/><circle cx="0" cy="-48" r="5" fill="#8E2A36"/>')
    elif kind == "drum":
        o += '<path d="M-42,-150 Q0,-168 42,-150" fill="none" stroke="#2D6F5B" stroke-width="7" stroke-linecap="round"/>'
    elif kind == "horn":
        o += '<rect x="-34" y="-154" width="68" height="10" rx="5" fill="#C8414F"/>'
    if hat:
        o += party_hat(hat, t)
    return o


def sheet():
    """ورقة الشخصيات للمعاينة."""
    global DEFS
    W, H = 1920, 1080
    items = [("leader", "laugh", None, "الزعيم"), ("chef", "happy", None, "الطاهي"), ("fat", "laugh", None, "البدينة"),
             ("snob", "smug", None, "المتكبر"), ("drum", "happy", None, "الطبّال"), ("horn", "shock", None, "عازف البوق"),
             ("kid", "dizzy", "#5BC0EB", "الصغير"), ("guest", "scared", None, "ضيف")]
    body = ""
    for i, (kd, ex, hat, name) in enumerate(items):
        x = 240 + (i % 4) * 480
        y = 470 + (i // 4) * 470
        arms = (0.9, 0.2) if kd == "leader" else (0.35, 0.35)
        body += f'<g transform="translate({x},{y}) scale(1.25)">{louse(kd, 0.6 + i, ex, arms=arms, hat=hat)}</g>'
        body += (f'<text x="{x}" y="{y + 60}" font-family="DejaVu Sans" font-weight="bold" font-size="34" fill="#3B2238" '
                 f'text-anchor="middle" direction="rtl">{name}</text>')
    bg = f'<rect width="{W}" height="{H}" fill="{lgrad("#FFF1DC", "#FFD9C2", "sbg")}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs()}{bg}{body}</svg>'


if __name__ == "__main__":
    import sys
    open(sys.argv[1], "w").write(sheet())
