# مسودة قصة حقيقية: رجل شبه مسن يتعلم رمي كرة السلة ويصبح ماهراً (بلا رندر قبل الموافقة)

def hoop(pen, t, ground):
    # لوح خلفي + حلقة + عمود (يُرسم دائماً في نفس المكان)
    pen.rect(680, 380, 830, 520, "#FFFFFF", 14)
    pen.rect(715, 430, 795, 500, "#FF8A1F", 6)
    pen.line([(755, 520), (755, ground)], 16, "#5B6B7A")
    pen.ellipse(755, 560, 60, 14, "#FF5A2A")
    # الشبكة: خيوط من الحلقة إلى أسفل
    for x in (705, 725, 745, 765, 785, 805):
        pen.line([(x, 560), (755 + (x - 755) * 0.45, 650)], 3, "#FFFFFF")
    pen.line([(705, 560), (805, 560)], 3, "#FFFFFF")

STORY = {
    "size": (1080, 1920),
    "characters": {
        "amu":  {"color": "#D9CBB0", "accent": "#5B6B7A", "accessories": ["glasses"]},
        "ali":  {"color": "#F4F1EA", "accent": "#FF8A1F", "accessories": ["cap"]},
        "sara": {"color": "#FFE3D3", "accent": "#7C5CFF", "accessories": ["bow", "hair"]},
    },
    "scenes": [
        {   # 1: العم يقف وحده ويحمل الكرة وينظر إلى السلة
            "dur": 8.0, "bg": "sky",
            "actors": {"amu": {"x": 360, "actions": [(0, "idle"), (3, "think")], "faces": [(0, "curious")]}},
            "props": [{"kind": "ball", "x": 430, "y": 1110, "layer": "front"}, {"draw": hoop}],
            "captions": [(0.5, 4.0, "عمّي يحب كرة السلة، لكنه لم يلعبها في حياته")],
        },
        {   # 2: المحاولة الأولى تخطئ السلة
            "dur": 10.0, "bg": "sky",
            "actors": {"amu": {"x": 360, "actions": [(0, "reach"), (1.5, "idle"), (4, "facepalm")], "faces": [(4, "sad")]}},
            "props": [{"draw": hoop}, {"kind": "ball", "x": [(0, 430), (1.4, 760), (2.0, 840)], "y": [(0, 1110), (1.0, 520), (2.0, 1200)], "layer": "front"}],
            "captions": [(0.5, 3.5, "المحاولة الأولى... الكرة تسقط قبل السلة")],
        },
        {   # 3: التدريب اليومي
            "dur": 14.0, "bg": "sunset",
            "actors": {"amu": {"x": 360, "actions": [(0, "reach"), (3, "idle"), (6, "reach"), (9, "idle"), (12, "cheer")], "faces": [(0, "neutral"), (12, "happy")]}},
            "props": [{"draw": hoop}, {"kind": "ball", "x": 430, "y": 1110, "layer": "front"}],
            "captions": [(0.5, 5.0, "كل يوم في المساء يعود إلى الساحة ويكرر الرمي")],
        },
        {   # 4: الأطفال ينضمون إليه
            "dur": 14.0, "bg": "sky",
            "actors": {
                "amu":  {"x": 360, "actions": [(0, "idle"), (2, "point")], "faces": [(0, "happy")]},
                "ali":  {"x": 600, "facing": -1, "actions": [(0, "idle"), (4, "reach")], "faces": [(0, "happy")]},
                "sara": {"x": 930, "facing": -1, "actions": [(0, "idle"), (6, "reach")], "faces": [(0, "happy")]},
            },
            "props": [{"draw": hoop}],
            "captions": [(0.5, 5.0, "الأطفال يتعلمون منه، ويتعلم منهم")],
        },
        {   # 5: الكرة تدخل السلة والجميع يهتف
            "dur": 12.0, "bg": "sunset",
            "actors": {
                "amu":  {"x": 360, "actions": [(0, "reach"), (2, "cheer")], "faces": [(2, "laugh")]},
                "ali":  {"x": 600, "facing": -1, "actions": [(0, "cheer")], "faces": [(0, "surprised")]},
                "sara": {"x": 930, "facing": -1, "actions": [(0, "cheer")], "faces": [(0, "laugh")]},
            },
            "props": [{"draw": hoop}, {"kind": "ball", "x": [(0, 440), (1.2, 755)], "y": [(0, 1000), (1.0, 520), (1.6, 600)], "layer": "front"}],
            "captions": [(0.5, 4.0, "الكرة تدخل السلة!")],
        },
        {   # 6: النهاية
            "dur": 12.0, "bg": "sky",
            "actors": {
                "amu":  {"x": 360, "actions": [(0, "idle"), (2, "wave")], "faces": [(0, "happy")]},
                "ali":  {"x": 600, "facing": -1, "actions": [(0, "wave")], "faces": [(0, "happy")]},
                "sara": {"x": 930, "facing": -1, "actions": [(0, "wave")], "faces": [(0, "happy")]},
            },
            "props": [{"draw": hoop}],
            "captions": [(0.5, 5.0, "لا يتأخر أحد عن أن يبدأ")],
        },
    ],
}
