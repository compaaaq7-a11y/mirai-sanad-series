import asyncio
ca='/root/.ccr/ca-bundle.crt'
import certifi; certifi.where=lambda: ca
import edge_tts
V={'a01':'يَا فَارِجَ الْهَمِّ، وَكَاشِفَ الْغَمِّ.','b01':'يَا فَارِجَ الْهَمِّ وَكَاشِفَ الْغَمِّ.',
   'a6':'يَا مَنْ لَمْ يَلِدْ وَلَمْ يُولَدْ وَلَمْ يَكُنْ لَهُ كُفْوًا أَحَدٌ.','b6':'يَا مَنْ لَمْ يَلِدْ وَلَمْ يُولَدْ وَلَمْ يَكُنْ لَّهُ كُفُوًا أَحَد.','c6':'يَا مَنْ لَمْ يَلِدْ، وَلَمْ يُولَدْ، وَلَمْ يَكُن لَهُ كُفُؤًا أَحَدٌ.',
   'a7':'اِعْصِمْنِي، وَطَهِّرْنِي، وَاذْهَبْ بِبَلِيَّتِي.','b7':'إِعْصِمْنِي وَطَهِّرْنِي، وَاذْهَبْ بِبَلِيَّتِي.'}
async def m():
    for k,p in V.items():
        for _ in range(3):
            try: await edge_tts.Communicate(p,'ar-AE-HamdanNeural',rate='-14%').save(f'{k}.mp3'); break
            except Exception as e: print(k,e)
asyncio.run(m())
