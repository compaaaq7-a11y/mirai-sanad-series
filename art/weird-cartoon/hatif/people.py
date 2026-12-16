"""«الهاتف» — رصّوص وغُصين بشريّان بالغان، دمى بيضاء بالكامل بخطوط سوداء رفيعة، فوق مدينة سوداء بخطوط بيضاء.
الأصل بين القدمين على الأرض، y للأسفل، والوجه نحو اليمين بزاوية ثلاثة أرباع (flip للعكس).
أطراف بمفصلين (ركبة/كوع) من الحلّ العكسي — حركة بشرية واقعية بلا أطراف مطاطية ولا قفزات كرتونية.
"""
import math, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/ads/characters/2d")
import skeleton2d as SK

INK = "#151517"
WHITE = "#F3F2EE"       # الجسد والملابس
FAR = "#CFCDC8"          # الأطراف البعيدة (عمق)
SHADE = "#DEDCD6"        # ظلال الطيّات
GREY = "#B9B7B2"         # القميص والبنطال الرمادي
HAIR = "#4E4C49"
LAST = {}
GLS = [""]


def f(p):
    return f"{p[0]:.1f},{p[1]:.1f}"


def shape(d, fill, w=2.6, op=1.0):
    o = f' opacity="{op:.2f}"' if op < 1 else ""
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round"{o}/>'


def line(d, w=1.6, col=INK, op=1.0):
    o = f' opacity="{op:.2f}"' if op < 1 else ""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{o}/>'


class P(dict):
    def g(self, k, d):
        return self.get(k, d)


def xf(p, dy, tilt, piv):
    a = math.radians(tilt)
    x, y = p[0] - piv[0], p[1] - piv[1]
    return (piv[0] + x * math.cos(a) - y * math.sin(a), piv[1] + dy + x * math.sin(a) + y * math.cos(a))


def capsule(a, b, c, w, col):
    d = f"M{f(a)} L{f(b)} L{f(c)}"
    return line(d, w + 5, INK) + line(d, w, col)


def limb(root, target, l1, l2, hint, w1, w2, col, label, min_angle=20):
    j, e = SK.solve(root, target, l1, l2, hint=hint, label=label, min_angle=min_angle)
    # قطعتان بعرضين (فخذ أعرض من الساق) بحدّ أسود
    out = line(f"M{f(root)} L{f(j)}", w1 + 5, INK) + line(f"M{f(j)} L{f(e)}", w2 + 5, INK)
    out += line(f"M{f(root)} L{f(j)}", w1, col) + line(f"M{f(j)} L{f(e)}", w2, col)
    return out, j, e


def hand(p, ang, col, s=1.0, grip=False):
    a = math.radians(ang)
    cx, cy = p[0] + math.cos(a) * 9 * s, p[1] + math.sin(a) * 9 * s
    out = f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{13 * s:.1f}" ry="{9.5 * s:.1f}" transform="rotate({ang:.1f} {cx:.1f} {cy:.1f})" fill="{col}" stroke="{INK}" stroke-width="2.4"/>'
    tx, ty = p[0] + math.cos(a - 0.9) * 12 * s, p[1] + math.sin(a - 0.9) * 12 * s
    out += line(f"M{f(p)} L{tx:.1f},{ty:.1f}", 6 * s + 4.4, INK) + line(f"M{f(p)} L{tx:.1f},{ty:.1f}", 6 * s, col)
    return out, (cx + math.cos(a) * 6 * s, cy + math.sin(a) * 6 * s)


CID = [0]


def phone(p, ang=0.0, s=1.0, cracked=False, screen=0.0, dead=False, ui=True):
    """هاتف ذكي حديث بنسب حقيقية: زوايا مستديرة، إطار رفيع، كاميرا أمامية، أزرار جانبية، ولمعة على الزجاج.
    screen 0..1 إضاءة الشاشة؛ cracked شرخ في الزجاج؛ dead شاشة سوداء تماماً."""
    w, h = 30 * s, 60 * s
    r = 6 * s
    g = f'<rect x="{-w / 2 - 1.2 * s:.1f}" y="{-h * 0.22:.1f}" width="{2.4 * s:.1f}" height="{h * 0.16:.1f}" fill="#3A3A3E"/>'   # زر الصوت
    g += f'<rect x="{w / 2 - 1.2 * s:.1f}" y="{-h * 0.28:.1f}" width="{2.4 * s:.1f}" height="{h * 0.1:.1f}" fill="#3A3A3E"/>'     # زر التشغيل
    g += f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="#1B1B1F" stroke="#F3F2EE" stroke-width="{1.6 * s:.1f}"/>'
    bz = 1.8 * s
    sx, sy, sw, sh = -w / 2 + bz, -h / 2 + bz, w - 2 * bz, h - 2 * bz
    lit = screen > 0.02 and not dead
    g += f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" rx="{r - bz:.1f}" fill="#08080A"/>'
    if lit:
        g += f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" rx="{r - bz:.1f}" fill="#E4EBF0" opacity="{screen:.2f}"/>'
        if ui:
            o = 0.55 * screen
            g += f'<rect x="{sx + 2.5 * s:.1f}" y="{sy + 5 * s:.1f}" width="{sw - 5 * s:.1f}" height="{1.2 * s:.1f}" fill="#7A8590" opacity="{o:.2f}"/>'
            for i in range(4):
                yy = sy + 12 * s + i * 9 * s
                g += f'<circle cx="{sx + 5 * s:.1f}" cy="{yy + 2 * s:.1f}" r="{2.4 * s:.1f}" fill="#7A8590" opacity="{o:.2f}"/>'
                g += f'<rect x="{sx + 9 * s:.1f}" y="{yy:.1f}" width="{sw - 13 * s - (i % 2) * 5 * s:.1f}" height="{1.6 * s:.1f}" rx="0.8" fill="#7A8590" opacity="{o:.2f}"/>'
                g += f'<rect x="{sx + 9 * s:.1f}" y="{yy + 3 * s:.1f}" width="{(sw - 13 * s) * 0.6:.1f}" height="{1.2 * s:.1f}" fill="#A5AEB6" opacity="{o:.2f}"/>'
    # لمعة قطرية على الزجاج
    g += f'<path d="M{sx + sw * 0.55:.1f},{sy:.1f} L{sx + sw:.1f},{sy:.1f} L{sx + sw:.1f},{sy + sh * 0.18:.1f} L{sx + sw * 0.2:.1f},{sy + sh * 0.62:.1f} L{sx:.1f},{sy + sh * 0.62:.1f} L{sx:.1f},{sy + sh * 0.44:.1f}Z" fill="#FFFFFF" opacity="{0.06 if lit else 0.13:.2f}"/>'
    g += f'<circle cx="0" cy="{sy + 2.8 * s:.1f}" r="{1.2 * s:.1f}" fill="#2C2C32" stroke="#55555C" stroke-width="0.5"/>'   # الكاميرا الأمامية
    if cracked:
        cx, cy = sx + sw * 0.3, sy + sh * 0.28
        col = "#2A2A2E" if lit else "#E8E8E4"
        d = ""
        for a_, ln in ((-150, 9), (-80, 10), (-20, 14), (40, 18), (95, 26), (150, 12), (200, 8)):
            ar = math.radians(a_)
            mx, my = cx + math.cos(ar) * ln * 0.5 * s, cy + math.sin(ar) * ln * 0.5 * s
            ex, ey = cx + math.cos(ar) * ln * s, cy + math.sin(ar) * ln * s
            d += f"M{cx:.1f},{cy:.1f} L{mx + 1.2 * s:.1f},{my:.1f} L{ex:.1f},{ey:.1f} "
        d += f"M{cx + 5 * s:.1f},{cy - 4 * s:.1f} L{cx + 9 * s:.1f},{cy + 2 * s:.1f} L{cx + 4 * s:.1f},{cy + 8 * s:.1f}"
        CID[0] += 1
        cid = f"crk{CID[0]}"
        g += f'<clipPath id="{cid}"><rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" rx="{r - bz:.1f}"/></clipPath>'
        g += f'<g clip-path="url(#{cid})">' + line(d, 0.55 * s, col, 0.85) + "</g>"
    return f'<g transform="translate({f(p)}) rotate({ang:.1f})">{g}</g>'


def phone_in_hand(wrist, s=1.0, ang=-8.0, col=WHITE, **kw):
    """الهاتف قائماً في راحة اليد: الأصابع تلتفّ على الحافة اليمنى، والإبهام على الشاشة."""
    a = math.radians(ang)
    up = (math.sin(a), -math.cos(a))          # اتجاه أعلى الهاتف
    rt = (math.cos(a), math.sin(a))
    c = (wrist[0] + up[0] * 30 * s + rt[0] * 6 * s, wrist[1] + up[1] * 30 * s + rt[1] * 6 * s)
    out = phone(c, ang, s, **kw)
    # الأصابع على الحافة اليمنى
    for i in range(3):
        fx = c[0] + rt[0] * 16 * s + up[0] * (-4 - 9 * i) * s
        fy = c[1] + rt[1] * 16 * s + up[1] * (-4 - 9 * i) * s
        out += f'<ellipse cx="{fx:.1f}" cy="{fy:.1f}" rx="{3.6 * s:.1f}" ry="{3.0 * s:.1f}" transform="rotate({ang:.1f} {fx:.1f} {fy:.1f})" fill="{col}" stroke="{INK}" stroke-width="1.8"/>'
    # راحة اليد تحت الحافة اليسرى السفلى
    px, py = c[0] - rt[0] * 12 * s - up[0] * 26 * s, c[1] - rt[1] * 12 * s - up[1] * 26 * s
    out += f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{9 * s:.1f}" ry="{11 * s:.1f}" transform="rotate({ang:.1f} {px:.1f} {py:.1f})" fill="{col}" stroke="{INK}" stroke-width="2.2"/>'
    # الإبهام على الشاشة
    t0 = (px + rt[0] * 2 * s - up[0] * 2 * s, py + rt[1] * 2 * s - up[1] * 2 * s)
    t1 = (c[0] - rt[0] * 3 * s - up[0] * 10 * s, c[1] - rt[1] * 3 * s - up[1] * 10 * s)
    out += line(f"M{f(t0)} L{f(t1)}", 5.5 * s + 3.6, INK) + line(f"M{f(t0)} L{f(t1)}", 5.5 * s, col)
    return out


def shoe(p, col, s=1.0, kind="sneaker"):
    x, y = p
    if kind == "sneaker":
        d = (f"M{x - 16 * s:.1f},{y - 16 * s:.1f} C{x - 4 * s:.1f},{y - 24 * s:.1f} {x + 14 * s:.1f},{y - 20 * s:.1f} {x + 24 * s:.1f},{y - 11 * s:.1f} "
             f"C{x + 38 * s:.1f},{y - 9 * s:.1f} {x + 40 * s:.1f},{y:.1f} {x + 32 * s:.1f},{y:.1f} L{x - 18 * s:.1f},{y:.1f} C{x - 22 * s:.1f},{y - 8 * s:.1f} {x - 20 * s:.1f},{y - 14 * s:.1f} {x - 16 * s:.1f},{y - 16 * s:.1f}Z")
        out = shape(d, col, 2.4)
        out += line(f"M{x - 18 * s:.1f},{y - 5 * s:.1f} L{x + 36 * s:.1f},{y - 5 * s:.1f}", 1.4)
        out += line(f"M{x + 2 * s:.1f},{y - 19 * s:.1f} l{7 * s:.1f},5 M{x + 8 * s:.1f},{y - 18 * s:.1f} l{7 * s:.1f},5", 1.2)
    else:
        d = (f"M{x - 14 * s:.1f},{y - 13 * s:.1f} C{x:.1f},{y - 18 * s:.1f} {x + 20 * s:.1f},{y - 13 * s:.1f} {x + 30 * s:.1f},{y - 6 * s:.1f} "
             f"C{x + 36 * s:.1f},{y - 3 * s:.1f} {x + 34 * s:.1f},{y:.1f} {x + 28 * s:.1f},{y:.1f} L{x - 16 * s:.1f},{y:.1f} C{x - 18 * s:.1f},{y - 6 * s:.1f} {x - 18 * s:.1f},{y - 10 * s:.1f} {x - 14 * s:.1f},{y - 13 * s:.1f}Z")
        out = shape(d, col, 2.4) + line(f"M{x - 16 * s:.1f},{y - 3 * s:.1f} L{x + 32 * s:.1f},{y - 3 * s:.1f}", 1.2)
    return out


# ------------------------------------------------------------------ الوجه
def face(c, p, t, who):
    """c مركز الرأس. التعابير: neutral, tired, worried, stress, sad_smile, smile, calm (عينان مغمضتان), surprised, talk."""
    x, y = c
    kind = p.g("face", "neutral")
    look = p.g("look", (0.0, 0.0))
    talk = p.g("talk", 0.0)
    blink = p.g("blink", 0.0)
    out = ""
    ex = [(x + 2, y - 2), (x + 22, y - 2)]
    sz = [0.85, 1.0]
    for i, (cx, cy) in enumerate(ex):
        s = sz[i]
        closed = kind == "calm" or blink > 0.5
        if closed:
            out += line(f"M{cx - 6 * s:.1f},{cy:.1f} Q{cx:.1f},{cy + 4:.1f} {cx + 6 * s:.1f},{cy:.1f}", 2.2)
            continue
        lid = {"tired": 0.45, "sad_smile": 0.35, "stress": 0.5, "worried": 0.2, "surprised": 0.0}.get(kind, 0.15)
        px, py = cx + look[0] * 2.4, cy + look[1] * 2
        out += f'<ellipse cx="{px:.1f}" cy="{py + 0.6:.1f}" rx="{3.6 * s:.1f}" ry="{4.6 * s:.1f}" fill="{INK}"/>'
        out += f'<circle cx="{px + 1:.1f}" cy="{py - 1.4:.1f}" r="1.1" fill="#FFFFFF"/>'
        ly = cy - 6 + lid * 7
        out += line(f"M{cx - 7 * s:.1f},{ly + 1:.1f} Q{cx:.1f},{ly - 2.5:.1f} {cx + 7 * s:.1f},{ly + 1:.1f}", 1.8)
        if kind in ("tired", "stress"):
            out += line(f"M{cx - 5 * s:.1f},{cy + 7:.1f} Q{cx:.1f},{cy + 9:.1f} {cx + 5 * s:.1f},{cy + 7:.1f}", 1.0, "#8A8884")
    # الحاجبان
    br = {"worried": (5, -3), "stress": (7, -2), "sad_smile": (4, -2), "surprised": (-2, -6), "tired": (2, 0), "smile": (-1, -2), "calm": (0, -1)}.get(kind, (0, 0))
    for i, (cx, cy) in enumerate(ex):
        inner = 1 if i == 0 else -1
        a0 = (cx - 7, cy - 13 + br[1] + (br[0] if inner < 0 else 0))
        a1 = (cx + 7, cy - 13 + br[1] + (br[0] if inner > 0 else 0))
        if i == 0:
            a0, a1 = (cx - 7, cy - 13 + br[1]), (cx + 6, cy - 13 + br[1] - br[0])
        else:
            a0, a1 = (cx - 6, cy - 13 + br[1] - br[0]), (cx + 7, cy - 13 + br[1])
        out += line(f"M{f(a0)} L{f(a1)}", 2.6 if who == "R" else 2.0)
    # الأنف
    out += line(f"M{x + 30:.1f},{y - 2:.1f} Q{x + 37:.1f},{y + 12:.1f} {x + 29:.1f},{y + 14:.1f}", 1.8)
    # الفم
    mx, my = x + 15, y + 24
    if talk > 0.05:
        h = 2 + 6 * talk
        out += f'<ellipse cx="{mx:.1f}" cy="{my:.1f}" rx="{6:.1f}" ry="{h / 2:.1f}" fill="#3A2A2A" stroke="{INK}" stroke-width="1.6"/>'
    elif kind in ("smile", "calm"):
        out += line(f"M{mx - 8:.1f},{my - 1:.1f} Q{mx:.1f},{my + 5:.1f} {mx + 8:.1f},{my - 2:.1f}", 2)
    elif kind == "sad_smile":
        out += line(f"M{mx - 7:.1f},{my + 1:.1f} Q{mx:.1f},{my + 3:.1f} {mx + 7:.1f},{my - 1:.1f}", 1.8)
    elif kind in ("worried", "stress"):
        out += line(f"M{mx - 7:.1f},{my + 2:.1f} Q{mx:.1f},{my - 3:.1f} {mx + 7:.1f},{my + 2:.1f}", 1.8)
    elif kind == "surprised":
        out += f'<ellipse cx="{mx:.1f}" cy="{my:.1f}" rx="4" ry="5" fill="#3A2A2A" stroke="{INK}" stroke-width="1.6"/>'
    else:
        out += line(f"M{mx - 7:.1f},{my:.1f} L{mx + 7:.1f},{my:.1f}", 1.8)
    if who == "R":   # لحية خفيفة غير محلوقة
        for i in range(14):
            a = 0.3 + i * 0.16
            out += f'<circle cx="{x + 4 + 30 * math.cos(a) * 0.9:.1f}" cy="{y + 8 + 26 * math.sin(a) * 0.8:.1f}" r="0.9" fill="#8A8884"/>'
    return out


def head(c, p, t, who, nod=0.0):
    x, y = c
    g = ""
    if who in ("R", "T"):
        g += shape(f"M{x - 32},{y + 4} C{x - 36},{y - 30} {x - 14},{y - 48} {x + 10},{y - 46} C{x + 34},{y - 44} {x + 40},{y - 20} {x + 36},{y + 2} "
                   f"C{x + 36},{y + 22} {x + 30},{y + 38} {x + 12},{y + 42} C{x - 6},{y + 44} {x - 22},{y + 34} {x - 26},{y + 18}Z", WHITE)
        g += shape(f"M{x - 14},{y + 2} q-10,-4 -8,8 q2,10 10,6Z", WHITE, 2)               # الأذن
        # شعر قصير أشعث
        hp = (f"M{x - 30},{y - 4} C{x - 34},{y - 30} {x - 16},{y - 50} {x + 8},{y - 48} C{x + 30},{y - 46} {x + 38},{y - 34} {x + 36},{y - 24} C{x + 22},{y - 34} {x},{y - 34} {x - 18},{y - 24} C{x - 22},{y - 16} {x - 24},{y - 8} {x - 24},{y + 2}Z") if who == "T" else \
             (f"M{x - 34},{y + 8} C{x - 44},{y - 14} {x - 40},{y - 40} {x - 24},{y - 50} C{x - 22},{y - 60} {x - 8},{y - 62} {x - 2},{y - 56} "
              f"C{x + 4},{y - 64} {x + 18},{y - 62} {x + 22},{y - 52} C{x + 32},{y - 54} {x + 40},{y - 44} {x + 38},{y - 34} C{x + 44},{y - 28} {x + 42},{y - 20} {x + 36},{y - 18} "
              f"C{x + 30},{y - 28} {x + 18},{y - 30} {x + 8},{y - 26} C{x + 2},{y - 22} {x - 4},{y - 24} {x - 8},{y - 28} C{x - 16},{y - 18} {x - 20},{y - 6} {x - 22},{y + 8}Z")
        g += shape(hp, HAIR, 2.6)
        g += line(f"M{x - 26},{y - 34} q10,-10 22,-12 M{x + 2},{y - 46} q10,-2 18,6 M{x - 30},{y - 10} q2,-12 8,-18", 1.2, "#8E8C88")
        if who == "T":  # نظّارة الفنّي
            g2 = f'<circle cx="{x + 2}" cy="{y - 2}" r="9" fill="none" stroke="{INK}" stroke-width="2.2"/><circle cx="{x + 23}" cy="{y - 2}" r="10" fill="none" stroke="{INK}" stroke-width="2.2"/>'
            g2 += line(f"M{x + 11},{y - 3} L{x + 13},{y - 3} M{x - 7},{y - 3} L{x - 16},{y - 6}", 2)
            GLS[0] = g2
    else:
        hair_back = (f"M{x - 10},{y - 50} C{x - 36},{y - 50} {x - 50},{y - 20} {x - 48},{y + 16} C{x - 48},{y + 38} {x - 46},{y + 56} {x - 40},{y + 66} "
                     f"L{x - 32},{y + 58} L{x - 26},{y + 68} L{x - 18},{y + 56} L{x - 10},{y + 62} C{x - 12},{y + 40} {x - 16},{y + 20} {x - 18},{y + 4}Z")
        g += shape(hair_back, HAIR, 2.6)
        g += shape(f"M{x + 26},{y - 30} C{x + 40},{y - 20} {x + 42},{y + 4} {x + 40},{y + 30} L{x + 30},{y + 26} C{x + 32},{y} {x + 30},{y - 16} {x + 22},{y - 26}Z", HAIR, 2.2)
        g += shape(f"M{x - 28},{y + 4} C{x - 32},{y - 28} {x - 12},{y - 44} {x + 10},{y - 42} C{x + 32},{y - 40} {x + 38},{y - 18} {x + 34},{y + 2} "
                   f"C{x + 34},{y + 20} {x + 28},{y + 36} {x + 12},{y + 40} C{x - 4},{y + 42} {x - 18},{y + 32} {x - 22},{y + 16}Z", WHITE)
        g += shape(f"M{x - 18},{y + 2} q-10,-4 -8,8 q2,10 10,6Z", WHITE, 2)
        # غرّة من مفرق جانبي تنسدل على الجبهة إلى الصدغ
        g += shape(f"M{x - 30},{y + 6} C{x - 34},{y - 30} {x - 10},{y - 56} {x + 14},{y - 50} C{x + 34},{y - 44} {x + 42},{y - 26} {x + 38},{y - 14} "
                   f"C{x + 30},{y - 26} {x + 16},{y - 30} {x + 4},{y - 34} C{x - 6},{y - 26} {x - 14},{y - 14} {x - 18},{y + 4} C{x - 22},{y + 10} {x - 28},{y + 12} {x - 30},{y + 6}Z", HAIR, 2.4)
        g += line(f"M{x - 4},{y - 44} q-14,8 -20,30 M{x + 10},{y - 46} q14,2 24,16 M{x - 40},{y + 10} q2,24 6,46", 1.2, "#8E8C88")
    g += face(c, p, t, "R" if who == "T" and False else who)
    if who == "T":
        g += GLS[0]
    return f'<g transform="rotate({nod:.1f} {x:.1f} {y + 40:.1f}) translate({x:.1f},{y + 40:.1f}) scale(1.1) translate({-x:.1f},{-y - 40:.1f})">{g}</g>'


# ------------------------------------------------------------------ الجسد
RIG = {
    "R": dict(hipY=-300, thigh=150, shin=142, shY=-466, up=114, fore=104, headY=-522, hipW=14, shW=30, legW=(40, 34), armW=(30, 25)),
    "G": dict(hipY=-284, thigh=142, shin=134, shY=-440, up=106, fore=96, headY=-494, hipW=13, shW=24, legW=(34, 28), armW=(25, 21)),
}


def walk(x, who="R", run=0.0, k=1.0):
    """دورة مشي/ركض واقعية: خطوة ورفع قدم وارتداد خفيف وأرجحة ذراعين معاكسة."""
    st, lf, ln = (70, 30, 34) if who == "R" else (60, 26, 30)
    st *= 1 + 0.5 * run
    lf *= 1 + 0.8 * run
    ph = x / (ln * k) * (0.75 if run else 1.0)
    s, c = math.sin(ph), math.cos(ph)
    rg = RIG[who]
    sw = (26 + 30 * run)
    d = dict(ankles=[(-4 + st * s, -12 - lf * max(0, c)), (4 - st * s, -12 - lf * max(0, -c))], dy=6 * abs(c) + 10 * run, tilt=4 + 10 * run,
             hands=[(-20 - sw * s, rg["shY"] + 210 - 40 * run), (24 + sw * s, rg["shY"] + 210 - 40 * run)])
    return d


def draw(who, p, t=0.0):
    rg = RIG["R" if who == "T" else who]
    dy, tilt = p.g("dy", 0.0), p.g("tilt", 0.0)
    piv = (0, rg["hipY"])
    T = lambda q: xf(q, dy, tilt, piv)
    hipF, hipN = T((-rg["hipW"], rg["hipY"])), T((rg["hipW"], rg["hipY"]))
    shF, shN = T((-rg["shW"] + 4, rg["shY"])), T((rg["shW"] + 4, rg["shY"]))
    ank = p.g("ankles", [(-22, -12), (24, -12)])
    hands = p.g("hands", [(-30, rg["shY"] + 212), (40, rg["shY"] + 212)])
    lw, aw = rg["legW"], rg["armW"]
    pants = WHITE if who == "R" else GREY
    pantsF = FAR if who == "R" else "#A9A7A2"
    out = ""
    # الذراع البعيدة
    sF, eF, hF = None, None, None
    a_svg, jF, eF = limb(shF, hands[0], rg["up"], rg["fore"], (shF[0] - 6, shF[1] + 320), aw[0], aw[1], FAR, f"{who}/ذراع0", 25)
    hsvg, tipF = hand(eF, math.degrees(math.atan2(eF[1] - jF[1], eF[0] - jF[0])), FAR)
    out += a_svg + hsvg
    # الساقان
    legs = []
    for i, (hp, an) in enumerate(((hipF, ank[0]), (hipN, ank[1]))):
        col = pantsF if i == 0 else pants
        sv, kn, ft = limb(hp, an, rg["thigh"], rg["shin"], (hp[0] + 80, (hp[1] + an[1]) / 2), lw[0], lw[1], col, f"{who}/ساق{i}", 25)
        legs.append((sv, kn, ft, col))
    for i, (sv, kn, ft, col) in enumerate(legs):
        out += sv
        out += shoe((ft[0] - 2, ft[1] + 12), FAR if i == 0 else WHITE, 1.0, "sneaker" if who == "R" else "flat")
    knees = [legs[0][1], legs[1][1]]
    # الحقيبة على الجهة البعيدة (خلف الجسد) لغُصين
    if who == "G":
        tb = T((-30, rg["hipY"] - 30))
        out += shape(f"M{tb[0] - 30:.1f},{tb[1] - 34:.1f} L{tb[0] + 22:.1f},{tb[1] - 34:.1f} L{tb[0] + 28:.1f},{tb[1] + 36:.1f} L{tb[0] - 34:.1f},{tb[1] + 36:.1f}Z", FAR, 2.2)
    # الجذع: سترة عمل (رصّوص) أو معطف طويل (غُصين)
    if who in ("R", "T"):
        top = [T(q) for q in ((-50, -470), (-8, -482), (22, -482), (58, -466), (56, -300), (50, -282), (-46, -282), (-52, -300))]
        d = f"M{f(top[0])} L{f(top[1])} L{f(top[2])} L{f(top[3])} C{f(T((64, -420)))} {f(T((60, -350)))} {f(top[4])} L{f(top[5])} L{f(top[6])} L{f(top[7])} C{f(T((-58, -360)))} {f(T((-58, -420)))} {f(top[0])}Z"
        out += shape(d, WHITE, 2.8)
        out += shape(f"M{f(T((-6, -480)))} L{f(T((8, -446)))} L{f(T((20, -480)))}Z", GREY, 2)       # قميص رمادي
        out += line(f"M{f(T((-10, -482)))} L{f(T((0, -458)))} L{f(T((8, -446)))} M{f(T((22, -482)))} L{f(T((18, -458)))} L{f(T((8, -446)))}", 2)   # الياقة
        out += line(f"M{f(T((8, -446)))} L{f(T((8, -290)))}", 1.8)                                    # السحّاب
        for px in ((-34, 26) if who == "R" else ()):
            out += line(f"M{f(T((px, -420)))} L{f(T((px + 22, -420)))} L{f(T((px + 22, -396)))} L{f(T((px, -396)))}Z M{f(T((px, -412)))} L{f(T((px + 22, -412)))}", 1.4)
        out += line(f"M{f(T((-40, -300)))} L{f(T((56, -300)))}", 1.4)
        out += line(f"M{f(T((-30, -360)))} q14,6 26,2", 1.0, "#8A8884")
        if who == "T":   # مريلة عمل رمادية
            out += shape(f"M{f(T((-30, -440)))} L{f(T((40, -440)))} L{f(T((50, -250)))} L{f(T((-40, -250)))}Z", "#C9C7C2", 2.4)
            out += line(f"M{f(T((-30, -440)))} L{f(T((-6, -478)))} M{f(T((40, -440)))} L{f(T((22, -478)))} M{f(T((-10, -330)))} l40,0", 2)
        if who == "R":
                out += line(f"M{f(T((34, -470)))} L{f(T((-30, -320)))}", 7 + 4.4, INK) + line(f"M{f(T((34, -470)))} L{f(T((-30, -320)))}", 7, "#5A5856")
        bg = T((-30, -300)) if who == "R" else None
        if bg: out += shape(f"M{bg[0] - 28:.1f},{bg[1] - 22:.1f} L{bg[0] + 16:.1f},{bg[1] - 22:.1f} L{bg[0] + 18:.1f},{bg[1] + 18:.1f} L{bg[0] - 30:.1f},{bg[1] + 18:.1f}Z", "#9A9894", 2.4)
        if bg: out += shape(f"M{bg[0] - 28:.1f},{bg[1] - 22:.1f} L{bg[0] + 16:.1f},{bg[1] - 22:.1f} L{bg[0] + 14:.1f},{bg[1] - 2:.1f} L{bg[0] - 26:.1f},{bg[1] - 2:.1f}Z", "#B3B1AC", 2)
    else:
        hemY = max(knees[0][1], knees[1][1]) + 30
        hl = min(knees[0][0], knees[1][0]) - 34
        hr = max(knees[0][0], knees[1][0]) + 30
        s0, s1 = T((-42, -446)), T((48, -446))
        d = (f"M{f(s0)} L{f(T((-6, -456)))} L{f(T((18, -456)))} L{f(s1)} C{f(T((58, -400)))} {f(T((52, -330)))} {f(T((50, -290)))} "
             f"L{hr:.1f},{hemY:.1f} L{hl:.1f},{hemY + 4:.1f} L{f(T((-52, -290)))} C{f(T((-54, -340)))} {f(T((-52, -400)))} {f(s0)}Z")
        out += shape(d, WHITE, 2.8)
        out += shape(f"M{f(T((-2, -456)))} L{f(T((10, -380)))} L{f(T((14, -300)))} L{f(T((24, -300)))} L{f(T((22, -380)))} L{f(T((16, -456)))}Z", GREY, 2)   # البلوزة بين طرفي المعطف
        out += line(f"M{f(T((-8, -458)))} L{f(T((2, -420)))} L{f(T((10, -380)))} M{f(T((20, -458)))} L{f(T((26, -420)))} L{f(T((22, -380)))}", 2)          # طيّة الياقة
        mid = ((hl + hr) / 2 + 8, hemY)
        out += line(f"M{f(T((24, -300)))} L{mid[0]:.1f},{mid[1]:.1f}", 1.6)
        out += line(f"M{f(T((30, -330)))} l18,0 M{f(T((-36, -330)))} l18,0", 1.4)                    # جيبان
        out += line(f"M{f(T((-20, -270)))} L{hl + 30:.1f},{hemY - 20:.1f}", 1.0, "#8A8884")
        # حزام الحقيبة على الكتف البعيد
        out += line(f"M{f(T((-20, -452)))} L{f(T((-40, -360)))}", 5 + 4, INK) + line(f"M{f(T((-20, -452)))} L{f(T((-40, -360)))}", 5, "#C9C7C2")
    # الرقبة والرأس
    nk = T((10, rg["shY"] - 10))
    hc = T((10 + p.g("headX", 0), rg["headY"]))
    out += line(f"M{f(nk)} L{hc[0] - 2:.1f},{hc[1] + 30:.1f}", 20 + 5, INK) + line(f"M{f(nk)} L{hc[0] - 2:.1f},{hc[1] + 30:.1f}", 20, WHITE)
    if who in ("R", "T"):
        out += line(f"M{f(T((-8, -480)))} L{f(T((0, -458)))} M{f(T((22, -480)))} L{f(T((18, -458)))}", 2)
    out += head(hc, p, t, who, p.g("nod", 0.0) + tilt * 0.3)
    # دفتر غُصين مضموم إلى الصدر
    if who == "G" and p.g("notebook", True):
        nb = T((20, -370))
        out += f'<g transform="translate({f(nb)}) rotate(-8)"><rect x="-26" y="-34" width="52" height="68" rx="3" fill="{SHADE}" stroke="{INK}" stroke-width="2.4"/>' + \
               "".join(f'<circle cx="-22" cy="{-28 + i * 10}" r="2" fill="none" stroke="{INK}" stroke-width="1.2"/>' for i in range(7)) + "</g>"
    # الذراع القريبة (عند الأذن: الهدف نسبةً إلى الرأس، والمرفق إلى الأسفل)
    ph = p.g("phone", None)
    if ph in ("ear", "handset"):
        hands = [hands[0], (hc[0] - 26, hc[1] + 30)]
        if ph == "ear":
            out += phone((hc[0] - 30, hc[1] + 6), 18, 1.05, screen=0.0)
        else:
            hx, hy = hc[0] - 30, hc[1] + 6
            out += f'<g transform="translate({hx:.1f},{hy:.1f}) rotate(14)"><path d="M-9,-40 C-16,-40 -16,-24 -8,-22 L-6,22 C-14,24 -14,40 -6,40 L8,40 C14,38 14,26 6,22 L4,-22 C12,-24 12,-40 6,-40Z" fill="#26262A" stroke="#F3F2EE" stroke-width="2"/></g>'
        LAST.setdefault(who, {})["ear"] = (hc[0] - 10, hc[1] + 40)
    a_svg, jN, eN = limb(shN, hands[1], rg["up"], rg["fore"], (shN[0] - 6, shN[1] + 320), aw[0], aw[1], WHITE, f"{who}/ذراع1", 25)
    out += a_svg
    cuff = (eN[0] + (jN[0] - eN[0]) * 0.18, eN[1] + (jN[1] - eN[1]) * 0.18)
    ang = math.degrees(math.atan2(eN[1] - jN[1], eN[0] - jN[0]))
    if ph in ("ear", "handset"):
        hsvg, tipN = hand(eN, ang, WHITE)
        out += hsvg
    elif ph == "near":
        tipN = eN
        out += phone_in_hand(eN, 1.25, p.g("phoneAng", -8.0), WHITE, cracked=(who == "R" and p.g("cracked", True)), screen=p.g("screen", 0.0), dead=p.g("dead", False))
    else:
        hsvg, tipN = hand(eN, ang, WHITE)
        out += hsvg
    out += line(f"M{cuff[0] - 10 * math.sin(math.radians(ang)):.1f},{cuff[1] + 10 * math.cos(math.radians(ang)):.1f} L{cuff[0] + 10 * math.sin(math.radians(ang)):.1f},{cuff[1] - 10 * math.cos(math.radians(ang)):.1f}", 1.6)
    LAST[who] = dict(LAST.get(who, {}), hand=[tipF, tipN], head=hc, knees=knees)
    return out


def place(svg, x, y, k=1.0, flip=False):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({-k if flip else k:.3f},{k:.3f})">{svg}</g>'


def subtitle_en(text, op=1.0, y=1030, size=30):
    """سطر الترجمة الإنجليزية تحت العربية."""
    text = text.replace("&", "&amp;")
    return (f'<text x="960" y="{y}" font-family="DejaVu Sans" font-style="italic" font-size="{size}" fill="#CFCDC8" stroke="#000" stroke-width="6" paint-order="stroke" '
            f'text-anchor="middle" opacity="{op:.2f}">{text}</text>')


def subtitle(text, op=1.0, y=990, size=40):
    """ترجمة سينمائية أسفل الشاشة للحوار القليل."""
    return (f'<text x="960" y="{y}" font-family="DejaVu Sans" font-size="{size}" fill="#F3F2EE" stroke="#000" stroke-width="7" paint-order="stroke" '
            f'text-anchor="middle" direction="rtl" opacity="{op:.2f}">{text}</text>')
