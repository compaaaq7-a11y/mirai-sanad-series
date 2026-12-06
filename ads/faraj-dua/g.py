import asyncio, sys
ca='/root/.ccr/ca-bundle.crt'
import certifi; certifi.where=lambda: ca
import edge_tts
PH=['يَا فَارِجَ الْهَمِّ.','وَكَاشِفَ الْغَمِّ.','يَا رَحْمَانَ الدُّنْيَا وَالْآخِرَةِ وَرَحِيمَهُمَا.','صَلِّ عَلَى مُحَمَّدٍ وَآلِ مُحَمَّدٍ.',
    'وَافْرُجْ هَمِّي، وَاكْشِفْ غَمِّي.','يَا وَاحِدُ، يَا أَحَدُ، يَا صَمَدُ.','يَا مَنْ لَمْ يَلِدْ وَلَمْ يُولَدْ وَلَمْ يَكُنْ لَهُ كُفُوًا أَحَدٌ.','اعْصِمْنِي، وَطَهِّرْنِي، وَاذْهَبْ بِبَلِيَّتِي.']
async def m():
    for i,p in enumerate(PH):
        for _ in range(3):
            try: await edge_tts.Communicate(p,'ar-AE-HamdanNeural',rate='-14%').save(f'p{i}.mp3'); break
            except Exception as e: print(i,e)
asyncio.run(m())
