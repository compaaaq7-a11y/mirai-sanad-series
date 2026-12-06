#!/usr/bin/env python3
"""مخرج البرومبت المحلي (مجاني، بلا إنترنت) — مطوَّر من فكرة cinema-director (MIT، SamurAIGPT).
يحوّل «موضوع + نيّة» إلى برومبت فيديو جاهز للنسخ (Kling/Veo) وفق قواعد سند وميراي:
لا كلام، لقطة واسعة بلا زوم، لا كتابة، حركة كاميرا واحدة، نهاية محددة، وثلاث تفاصيل فيزيائية.

  python3 direct_prompt.py --subject "Sanad releases his falcon at sunset" --intent epic \
      --env "wind lifts sand grains off the dune crest" --body "his gloved arm snaps upward" \
      --motif "one falcon cry" --end "the falcon is a small dot circling the sun" [--chars] [--ad]
"""
import argparse

INTENTS = {   # الإطار، الحركة الوحيدة، الضوء
    'reveal': ('low-angle wide shot, 24mm', 'slow crane up, then hold', 'warm rim light from a low sun'),
    'tense': ('static wide shot, eye level, 28mm', 'locked camera; all motion happens inside the frame', 'light cools, long shadows stretch across the sand'),
    'introspective': ('medium-wide shot, 35mm, full body in frame', 'very slow push-in that stops before the waist', 'soft window-like side light'),
    'epic': ('extreme wide shot, 24mm, characters small in frame', 'slow lateral glide (truck) at constant speed', 'golden hour, soft volumetric rays'),
    'melancholy': ('medium-wide profile shot, 35mm', 'slow pull-out, then hold', 'blue hour, gentle desaturated tones'),
    'joy': ('wide shot, 24mm, both characters full body with headroom', 'static, or a slow lateral glide', 'warm frontal light'),
    'warmth': ('wide shot, 24mm, characters close together', 'static', 'warm pool of light on the characters under a starry sky'),
}
CHARS = ('[Character A: Sanad — small cartoon boy, round face, big dark eyes, wavy brown hair with one curl on the forehead, '
         'beige knitted V-neck sweater vest with a small teddy-bear patch over a red-and-cream plaid shirt, brown corduroy trousers, white sneakers. Thick white sticker outline.]\n'
         '[Character B: Mirai — small cartoon girl, round face, big dark eyes, curly brown hair in two pigtails each tied with two small yellow beads, '
         'cream knitted hooded cardigan with dark-brown buttons, slim dark-gray leggings, tiny gold stud earrings. Thick white sticker outline.]\n')
STYLE = ('Style: layered cut-paper diorama, matte cream paper grain, thin dark ink edges, soft drop shadows between paper layers, '
         'halftone dots, warm justified light. Vertical 9:16.')
BANNED = ['cinematic', 'epic', 'stunning', 'masterpiece', 'beautiful', '4k', '8k', 'hyper-realistic', 'professional', 'dynamic camera']


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--subject', required=True); ap.add_argument('--intent', default='joy', choices=sorted(INTENTS))
    ap.add_argument('--env', required=True, help='ضغط البيئة (حقيقة فيزيائية)'); ap.add_argument('--body', required=True, help='فعل جسدي صغير')
    ap.add_argument('--motif', required=True, help='موتيف صوتي أو بصري'); ap.add_argument('--end', required=True, help='الصورة الأخيرة')
    ap.add_argument('--duration', type=int, default=5); ap.add_argument('--chars', action='store_true', help='أضف كتلة هوية سند وميراي')
    ap.add_argument('--ad', action='store_true', help='إعلان: يُسمح بنص يُضاف في المونتاج (لا يولَّد)')
    a = ap.parse_args()
    for w in BANNED:   # كلمات كسولة لا تُرسم
        for f in ('subject', 'env', 'body', 'motif', 'end'):
            if w in getattr(a, f).lower(): ap.error(f'«{w}» في --{f}: كلمة كسولة لا تُرسم — استبدلها بحقيقة فيزيائية (dramaturgy §2)')
    frame, move, light = INTENTS[a.intent]
    out = (CHARS if a.chars else '') + (
        f'{a.subject}. {a.body}.\n'
        f'Environment: {a.env}. Light: {light}.\n'
        f'Camera: {frame}; {move}. No zoom, no close-ups, no Dutch angle, no handheld shake.\n'
        f'Motif: {a.motif}.\nEnd on: {a.end}.\n{STYLE} Duration {a.duration}s.\n'
        'No speech, no talking mouths, no text, no letters, no logos. Audio off (music and SFX are added in the edit).')
    if a.ad: out = out.replace('No speech, no talking mouths, ', '')
    print(out)


if __name__ == '__main__':
    main()
