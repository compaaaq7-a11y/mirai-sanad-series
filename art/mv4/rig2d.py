"""هيكل عظمي ثنائي الأبعاد للرسوم المسطّحة (Flat 2D Vector).
كل عظمة لها مفصل (إزاحة من أبيها) وزاوية دوران بالدرجات، وتُرسم أجزاؤها في إحداثياتها المحلية.
الترتيب في العمق (z) مستقل عن الشجرة، فتُرسم الذراع الخلفية خلف الجسم والأمامية أمامه.
فيه أيضاً: حلّ IK لعظمتين (الساق) ودورة مشي تثبّت القدم على الأرض."""
import math


class Bone:
    __slots__ = ("name", "parent", "x", "y", "a", "sx", "sy", "parts")

    def __init__(self, name, parent=None, x=0.0, y=0.0, a=0.0):
        self.name, self.parent, self.x, self.y, self.a = name, parent, x, y, a
        self.sx = self.sy = 1.0
        self.parts = []          # (z, svg)


def _mul(m, n):
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return (a * A + c * B, b * A + d * B, a * C + c * D, b * C + d * D, a * E + c * F + e, b * E + d * F + f)


class Rig:
    def __init__(self):
        self.b = {}
        self.root = self.add("root")

    def add(self, name, parent=None, x=0.0, y=0.0, a=0.0):
        bn = Bone(name, self.b[parent] if parent else None, x, y, a)
        self.b[name] = bn
        return bn

    def __getitem__(self, k):
        return self.b[k]

    def part(self, bone, z, svg):
        self.b[bone].parts.append((z, svg))

    def mat(self, bn):
        r = math.radians(bn.a)
        cs, sn = math.cos(r), math.sin(r)
        local = (cs * bn.sx, sn * bn.sx, -sn * bn.sy, cs * bn.sy, bn.x, bn.y)
        return _mul(self.mat(bn.parent), local) if bn.parent else local

    def world(self, name, px=0.0, py=0.0):
        a, b, c, d, e, f = self.mat(self.b[name])
        return (a * px + c * py + e, b * px + d * py + f)

    def render(self):
        items = []
        for bn in self.b.values():
            if not bn.parts:
                continue
            m = self.mat(bn)
            for z, s in bn.parts:
                items.append((z, f'<g transform="matrix({m[0]:.4f},{m[1]:.4f},{m[2]:.4f},{m[3]:.4f},{m[4]:.2f},{m[5]:.2f})">{s}</g>'))
        items.sort(key=lambda it: it[0])
        return "".join(s for _, s in items)


# ── الحركة ──
def ease(u):
    u = min(1.0, max(0.0, u))
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ik2(dx, dy, l1, l2, bend=1):
    """ساق من عظمتين معلّقة نحو +y. (dx,dy) موضع القدم من الورك. bend=+1 الركبة نحو +x.
    تُرجع (زاوية الفخذ، زاوية الساق نسبةً للفخذ) بالدرجات."""
    dist = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 0.01))
    phi = math.atan2(-dx, dy)
    A = math.acos(max(-1.0, min(1.0, (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist))))
    B = math.acos(max(-1.0, min(1.0, (l1 * l1 + l2 * l2 - dist * dist) / (2 * l1 * l2))))
    th = phi - bend * A
    return math.degrees(th), math.degrees(bend * (math.pi - B))


def gait(dist, stride, off=0.0, lift=26.0, stance=0.6):
    """موضع القدم نسبةً للجسم أثناء المشي: في مرحلة الارتكاز تثبت القدم على الأرض (تتراجع نسبةً للجسم
    بنفس سرعة تقدّمه)، وفي مرحلة الأرجحة تتقدّم وترتفع بقوس. dist = المسافة المقطوعة."""
    p = (dist / stride + off) % 1.0
    h = stance * stride / 2
    if p < stance:
        return h - (p / stance) * 2 * h, 0.0, True
    q = (p - stance) / (1 - stance)
    return -h + smooth(q) * 2 * h, -math.sin(math.pi * q) * lift, False
