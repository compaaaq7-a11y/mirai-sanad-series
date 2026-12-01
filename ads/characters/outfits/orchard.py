#!/usr/bin/env python3
"""زيّ «البستان» (لحلقة «يا تفاحة يا حمرا»): يصنع chars-v2-orchard.part.svg من الشكل الرسمي v2.
الوجهان والشعر والأجزاء القابلة للتحريك (S/M، SaL/SaR/MaL/MaR، SH/MH…) لا تتغيّر؛ تتبدّل الملابس فقط وتُضاف قبعة قش.
سند: أوفرول جينز بحمّالات فوق قميص أحمر + رقعة تفاحة. ميراي: فستان أحمر بنقاط بيضاء وجوارب فاتحة وحذاء أحمر."""
import os
H = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(H, '..', 'chars-v2.part.svg'); OUT = os.path.join(H, '..', 'chars-v2-orchard.part.svg')
s = open(SRC, encoding='utf-8').read()
INK = '#3a2416'

def rep(old, new):
    global s
    assert old in s, old[:80]; s = s.replace(old, new, 1)

# ---------- تعريفات جديدة ----------
rep('<!-- DEFS -->', '''<!-- DEFS -->
    <pattern id="dotsR" width="34" height="34" patternUnits="userSpaceOnUse"><rect width="34" height="34" fill="#e23a3f"/><circle cx="8" cy="8" r="4.5" fill="#fff"/><circle cx="25" cy="25" r="4.5" fill="#fff"/></pattern>
    <linearGradient id="denim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5b8fd0"/><stop offset="1" stop-color="#3b68a8"/></linearGradient>
    <linearGradient id="redShirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0524a"/><stop offset="1" stop-color="#c8302c"/></linearGradient>
    <linearGradient id="straw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6d77e"/><stop offset="1" stop-color="#d9ad4c"/></linearGradient>''')

# ---------- سند ----------
rep('<path d="M285 1380 H455 L458 1662 H392 L372 1470 L350 1662 H282 Z" fill="url(#cord)"/>',
    '<path d="M285 1380 H455 L458 1662 H392 L372 1470 L350 1662 H282 Z" fill="url(#denim)"/>'
    '<path d="M300 1420 V1640 M444 1420 V1640 M372 1480 V1400" stroke="#9cc0ec" stroke-width="3" stroke-dasharray="8 6" fill="none"/>')
rep('<path d="M284 1640 H352 M390 1640 H458" stroke="#4a2e18" stroke-width="6"/>', '<path d="M284 1640 H352 M390 1640 H458" stroke="#2a4f86" stroke-width="8"/>')
for side in ('M282 1205 Q 250 1290 258 1385', 'M462 1205 Q 494 1290 486 1385'):
    rep(f'<path d="{side}" fill="none" stroke="url(#plaid)" stroke-width="52"/>', f'<path d="{side}" fill="none" stroke="url(#redShirt)" stroke-width="52"/>')
rep('<path d="M268 1170 Q 370 1135 472 1170 L478 1395 Q 370 1415 262 1395 Z" fill="url(#plaid)"/>', '<path d="M268 1170 Q 370 1135 472 1170 L478 1395 Q 370 1415 262 1395 Z" fill="url(#redShirt)"/>')
# الصدرية ← صدر الأوفرول وحمّالتاه
a = s.index('<path d="M292 1180 L370 1268 L448 1180 L470 1400 Q 370 1420 270 1400 Z" fill="url(#knitB)"/>')
b = s.index('<!-- ياقة القميص -->')
s = s[:a] + f'''<path d="M300 1180 L318 1262 M440 1180 L422 1262" stroke="{INK}" stroke-width="30" fill="none"/><path d="M300 1180 L318 1262 M440 1180 L422 1262" stroke="url(#denim)" stroke-width="20" fill="none"/>
    <path d="M308 1258 H432 L446 1402 Q 370 1418 294 1402 Z" fill="url(#denim)"/>
    <path d="M318 1272 H422 L432 1392 Q 370 1404 308 1392 Z" fill="none" stroke="#9cc0ec" stroke-width="3" stroke-dasharray="8 6"/>
    <circle cx="318" cy="1266" r="9" fill="#f2c24a" stroke-width="4"/><circle cx="422" cy="1266" r="9" fill="#f2c24a" stroke-width="4"/>
    <!-- جيب برقعة تفاحة -->
    <path d="M336 1300 H404 V1352 Q 370 1364 336 1352 Z" fill="#4c7fc0" stroke-width="5"/>
    <g transform="translate(370 1326)" stroke-width="3"><circle r="15" fill="#e8343c"/><path d="M0 -14 Q 2 -22 6 -25" fill="none" stroke="#6a3e1e"/><ellipse cx="9" cy="-20" rx="7" ry="4" fill="#5fbf4a"/><circle cx="-5" cy="-5" r="4" fill="#fff" stroke="none" opacity=".7"/></g>
    ''' + s[b:]
rep('Z" fill="url(#plaid)" stroke-width="5"/>', 'Z" fill="#c42a2a" stroke-width="5"/>')   # ياقة حمراء
a = s.index('<!-- الدبدوب على الصدرية -->'); b = s.index('<g id="SaR">')
s = s[:a] + s[b:]   # الدبدوب يبقى للزيّ الرسمي فقط
# قبعة قش لسند (داخل الرأس لتميل معه)
rep('''      <path id="SM" d="" fill="#8a2a2a"/><path id="ST" d="" fill="#ff7c8c" stroke="none"/>
    </g></g>''', f'''      <path id="SM" d="" fill="#8a2a2a"/><path id="ST" d="" fill="#ff7c8c" stroke="none"/>
      <g class="hat"><ellipse cx="372" cy="742" rx="212" ry="44" fill="url(#straw)"/><path d="M262 744 Q 262 640 372 632 Q 482 640 482 744 Q 372 768 262 744 Z" fill="url(#straw)"/>
        <path d="M266 722 Q 372 746 478 722 L480 742 Q 372 766 264 742 Z" fill="#e8343c" stroke-width="5"/><path d="M300 690 q 30 -8 60 0 M380 676 q 34 -8 68 4" fill="none" stroke="#b8893a" stroke-width="4"/></g>
    </g></g>''')

# ---------- ميراي ----------
for i, leg in enumerate(('#3a2416" stroke-width="54"', '#4a4a52" stroke-width="40"')):
    pass
rep('<path d="M680 1500 L676 1675 M760 1500 L766 1675" stroke="#4a4a52" stroke-width="40" fill="none"/>', '<path d="M680 1500 L676 1675 M760 1500 L766 1675" stroke="#fbe9ec" stroke-width="40" fill="none"/>')
rep('Q 706 1690 698 1712 L640 1712 Q 626 1708 628 1690 Z" fill="#fff"/>', 'Q 706 1690 698 1712 L640 1712 Q 626 1708 628 1690 Z" fill="#d62f35"/>')
rep('Q 816 1710 802 1712 L750 1712 Q 740 1690 744 1660 Z" fill="#fff"/>', 'Q 816 1710 802 1712 L750 1712 Q 740 1690 744 1660 Z" fill="#d62f35"/>')
rep('<path d="M634 1700 H700 M748 1700 H812" stroke="#ff8fb0" stroke-width="6"/>', '<path d="M640 1672 H698 M748 1672 H806" stroke="#fff" stroke-width="6"/>')
for side in ('M642 1212 Q 606 1290 614 1370', 'M798 1212 Q 834 1290 826 1370'):
    rep(f'<path d="{side}" fill="none" stroke="url(#knit)" stroke-width="46"/>', f'<path d="{side}" fill="none" stroke="url(#dotsR)" stroke-width="46"/>')
a = s.index('<!-- سترة صوف كريمية طويلة بأضلاع -->'); b = s.index('<g id="MaR">')
s = s[:a] + f'''<!-- فستان أحمر بنقاط بيضاء -->
    <path d="M648 1165 Q 720 1138 792 1165 L 846 1452 Q 720 1494 594 1452 Z" fill="url(#dotsR)"/>
    <path d="M600 1446 Q 720 1486 840 1446" fill="none" stroke="#fff" stroke-width="12" stroke-dasharray="14 8"/>
    <path d="M652 1250 Q 720 1270 788 1250" fill="none" stroke="#b8222a" stroke-width="8"/>
    <!-- ياقة بيضاء مستديرة -->
    <path d="M656 1158 Q 680 1206 720 1200 Q 760 1206 784 1158 Q 752 1180 720 1182 Q 688 1180 656 1158 Z" fill="#fff"/>
    ''' + s[b:]
rep('''      <path id="MM" d="" fill="#9a2a3a"/><path id="MT" d="" fill="#ff8596" stroke="none"/>
    </g></g>''', f'''      <path id="MM" d="" fill="#9a2a3a"/><path id="MT" d="" fill="#ff8596" stroke="none"/>
      <g class="hat"><ellipse cx="720" cy="752" rx="190" ry="40" fill="url(#straw)"/><path d="M622 754 Q 622 664 720 656 Q 818 664 818 754 Q 720 776 622 754 Z" fill="url(#straw)"/>
        <path d="M626 734 Q 720 756 814 734 L816 752 Q 720 774 624 752 Z" fill="#e8343c" stroke-width="5"/>
        <g transform="translate(796 738)" stroke-width="3"><circle r="16" fill="#e8343c"/><ellipse cx="10" cy="-18" rx="8" ry="4" fill="#5fbf4a"/><circle cx="-5" cy="-5" r="4" fill="#fff" stroke="none" opacity=".7"/></g></g>
    </g></g>''')
open(OUT, 'w', encoding='utf-8').write(s); print('→', OUT, len(s))
