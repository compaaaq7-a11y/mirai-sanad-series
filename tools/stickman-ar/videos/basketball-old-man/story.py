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
        {   # 1: طبطبة الكرة في البداية
            "sfx": [(0.5,"thud"),(1.5,"thud"),(2.5,"thud"),(3.5,"thud"),(4.5,"thud"),(5.5,"thud")],
            "dur": 6.0, "bg": "sky",
            "actors": {"amu": {"x": 360, "actions": [(0, "idle")], "faces": [(0, "curious")]}},
            "props": [{"draw": hoop},
                      {"kind": "ball", "x": 430, "y": [(0,1000),(0.5,1280),(1.0,1000),(1.5,1280),(2.0,1000),(2.5,1280),(3.0,1000),(3.5,1280),(4.0,1000),(4.5,1280),(5.0,1000),(5.5,1280)], "layer": "front"}],
        },
        {   # 2: الرمية الأولى تخطئ، والكرة تتدحرج على الأرض
            "sfx": [(0.9,"whoosh"),(1.6,"thud"),(2.2,"thud")],
            "dur": 6.0, "bg": "sky",
            "actors": {"amu": {"x": 360, "actions": [(0, "reach"), (1.2, "idle"), (3.0, "facepalm")], "faces": [(3.0, "sad")]}},
            "props": [{"draw": hoop},
                      {"kind": "ball", "x": [(0,430),(1.0,760),(1.5,700),(2.2,760),(2.8,820),(6.0,1040)],
                       "y": [(0,1000),(0.8,520),(1.1,560),(1.6,1280),(2.2,1140),(2.8,1280),(6.0,1280)], "layer": "front"}],
        },
        {   # 3: تدريب سريع، الكرة تعود إليه وتتدحرج بعيداً ثم تعود
            "sfx": [(0.5,"thud"),(1.5,"thud"),(2.5,"thud"),(3.5,"thud")],
            "dur": 6.0, "bg": "sunset",
            "actors": {"amu": {"x": 360, "actions": [(0, "reach"), (2.0, "idle"), (4.0, "reach")], "faces": [(0, "neutral"), (5.0, "happy")]}},
            "props": [{"draw": hoop},
                      {"kind": "ball", "x": [(0,430),(1.0,600),(3.0,300),(6.0,300)],
                       "y": [(0,1000),(0.5,1280),(1.5,1280),(2.5,1000),(3.5,1280),(6.0,1280)], "layer": "front"}],
        },
        {   # 4: الأطفال ينضمون إليه
            "sfx": [(1.5,"pop"),(2.0,"pop"),(2.5,"ding")],
            "dur": 6.0, "bg": "sky",
            "actors": {
                "amu":  {"x": 360, "actions": [(0, "idle"), (1.5, "point")], "faces": [(0, "happy")]},
                "ali":  {"x": 600, "facing": -1, "actions": [(0, "idle"), (2.0, "reach")], "faces": [(0, "happy")]},
                "sara": {"x": 930, "facing": -1, "actions": [(0, "idle"), (2.5, "reach")], "faces": [(0, "happy")]},
            },
            "props": [{"draw": hoop}],
        },
        {   # 5: الكرة تدخل الشبكة بحركة سينمائية (تكبير على السلة)
            "sfx": [(0.8,"whoosh"),(1.2,"ding"),(2.5,"pop")],
            "dur": 7.0, "bg": "sunset",
            "actors": {
                "amu":  {"x": 360, "actions": [(0, "reach"), (2.5, "cheer")], "faces": [(2.5, "laugh")]},
                "ali":  {"x": 600, "facing": -1, "actions": [(0, "cheer")], "faces": [(0, "surprised")]},
                "sara": {"x": 930, "facing": -1, "actions": [(0, "cheer")], "faces": [(0, "laugh")]},
            },
            "props": [{"draw": hoop},
                      {"kind": "ball", "x": [(0,430),(0.8,700),(1.2,755),(1.6,755)],
                       "y": [(0,1000),(0.6,480),(1.0,600),(1.3,650),(1.7,760)], "layer": "front"}],
            "camera": [(0, 1, 540, 960), (0.9, 1.8, 755, 620), (4.0, 1.8, 755, 620), (5.0, 1, 540, 960)],
        },
        {   # 6: النهاية
            "sfx": [(0.5,"ding"),(1.0,"boing")],
            "dur": 5.0, "bg": "sky",
            "actors": {
                "amu":  {"x": 360, "actions": [(0, "idle"), (1.0, "wave")], "faces": [(0, "happy")]},
                "ali":  {"x": 600, "facing": -1, "actions": [(0, "wave")], "faces": [(0, "happy")]},
                "sara": {"x": 930, "facing": -1, "actions": [(0, "wave")], "faces": [(0, "happy")]},
            },
            "props": [{"draw": hoop}],
        },
    ],
}
