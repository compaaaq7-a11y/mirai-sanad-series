# مسودة للمشاورة فقط: شخصيتان، بلا رندر نهائي
STORY = {
    "size": (1080, 1920),
    "characters": {
        "ali":  {"color": "#F4F1EA", "accent": "#FF8A1F", "accessories": ["cap"]},
        "sara": {"color": "#FFE3D3", "accent": "#7C5CFF", "accessories": ["bow", "hair"]},
    },
    "scenes": [{
        "dur": 4.0,
        "bg": "sky",
        "actors": {
            "ali":  {"x": 300, "actions": [(0, "idle"), (1.5, "wave")], "faces": [(0, "happy")]},
            "sara": {"x": 760, "facing": -1, "actions": [(0, "idle")], "faces": [(0, "curious")]},
        },
        "captions": [(0.3, 2.5, "مرحبا!")],
    }],
}
