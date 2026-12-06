import asyncio
ca='/root/.ccr/ca-bundle.crt'
import certifi; certifi.where=lambda: ca
import edge_tts
PH=['قَالَ النَّبِيُّ صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ:',
    'مَا أَصَابَ أَحَدًا قَطُّ هَمٌّ وَلَا حَزَنٌ، فَقَالَ هَذَا الدُّعَاءَ،',
    'إِلَّا أَذْهَبَ اللَّهُ هَمَّهُ، وَأَبْدَلَهُ مَكَانَ حُزْنِهِ فَرَحًا.']
async def m():
    for i,p in enumerate(PH):
        for _ in range(3):
            try: await edge_tts.Communicate(p,'ar-AE-HamdanNeural',rate='-10%').save(f'h{i}.mp3'); break
            except Exception as e: print(i,e)
asyncio.run(m())
