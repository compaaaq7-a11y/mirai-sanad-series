// سند وميراي #9 «الفلفلة الحمراء» (~21.8 ث، بلا كلام ولا كتابة).
// القصة: سند يظنّ الفلفلة الحمراء فراولة فيقضمها ← تأخير مضحك ← «الفيضان الأحمر» وبخار من أذنيه ← يركض ويتنفّس ناراً ←
// ميراي تأتيه بالحليب فيهدأ ← تعلّمه الفرق، ويأكل فراولة حقيقية ← ميراي تقضم الفلفلة نفسها… (نهاية تلتفّ على البداية).
// الحركة: وضعيات مفتاحية (K) تنساب بينها + طبقة خمول دائمة + تأخّر الرأس والأطراف + تمهيد قبل كل فعل + وقفات بعد الاستقرار.
const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); };
const lerp = (a, b, p) => a + (b - a) * p, seg = (t, a, b) => clamp((t - a) / (b - a)), TAU = Math.PI * 2;
const eout = p => 1 - Math.pow(1 - clamp(p), 3), wave = (t, per, ph = 0) => Math.sin((t / per + ph) * TAU);
const bump = (t, c, w) => Math.exp(-(((t - c) / w) ** 2));
const rnd = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const mk = (tag, attrs, parent, html) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; if (parent) (typeof parent === 'string' ? $(parent) : parent).appendChild(e); return e; };
const f1 = v => (+v).toFixed(1), DUR = 21.8, INK = '#3a2416', SH20 = 'rgba(58,36,22,.2)';
// مفاتيح منسابة: [[t, v], ...] — smoothstep بين كل مفتاحين (تكرار القيمة = وقفة)
const K = (keys, t) => { if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [t0, v0] = keys[i - 1], [t1, v1] = keys[i]; return lerp(v0, v1, sm((t - t0) / (t1 - t0))); }
  return keys[keys.length - 1][1]; };

// =================== المطبخ (طلاء سيل مسطّح + خط حبر 6 + ظلّ حادّ واحد) ===================
const L6 = `stroke="${INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"`;
$('room').innerHTML = `
  <rect x="-400" y="-900" width="1900" height="2700" fill="#f7ecd6"/>
  <rect x="-400" y="1180" width="1900" height="540" fill="url(#kashi)"/>
  <path d="M-400 1180 H1500" ${L6} fill="none"/><path d="M-400 1196 H1500" stroke="#2f6fa8" stroke-width="8"/>
  <!-- نافذة بسماء وشمس ونبتة -->
  <g><rect x="90" y="200" width="420" height="500" rx="16" fill="url(#winSky)" ${L6}/>
    <circle id="sun" cx="400" cy="320" r="56" fill="#ffd95a" ${L6}/>
    <path id="cloud1" d="M140 470 q 0 -40 44 -40 q 20 -40 64 -20 q 50 -8 50 36 q 30 10 10 34 h-160 q -24 -4 -8 -10 Z" fill="#fff" stroke="${INK}" stroke-width="5"/>
    <path d="M300 200 V700 M90 450 H510" stroke="${INK}" stroke-width="10"/>
    <rect x="70" y="690" width="460" height="34" rx="8" fill="#e9d3ac" ${L6}/>
    <g id="plant" transform="translate(150 690)"><path d="M-34 -70 h68 l-8 70 h-52 Z" fill="#d9774b" ${L6}/><path d="M-34 -70 h68" stroke="${SH20}" stroke-width="14"/>
      <g id="leaves">${[-55, -20, 15, 50].map((a, i) => `<path d="M0 -70 q ${f1(Math.sin(a * Math.PI / 180) * 40)} -60 ${f1(Math.sin(a * Math.PI / 180) * 90)} ${-110 + i % 2 * 25} q ${f1(-Math.sin(a * Math.PI / 180) * 30)} 30 ${f1(-Math.sin(a * Math.PI / 180) * 90)} ${110 - i % 2 * 25} Z" fill="${i % 2 ? '#5fae49' : '#4c9a3c'}" stroke="${INK}" stroke-width="5"/>`).join('')}</g></g>
    <path d="M440 260 h52 M100 640 h80" stroke="#fff" stroke-width="8" opacity=".6"/></g>
  <!-- رفّ بتوابل (وبرطمان فلفل أحمر: تمهيد بصري) -->
  <g><rect x="640" y="600" width="430" height="24" fill="#b9814f" ${L6}/><path d="M660 624 l20 40 M1050 624 l-20 40" ${L6}/>
    ${[[680, '#f2c14e', 70], [760, '#e8452e', 86], [850, '#7cc25e', 64], [930, '#f6efe2', 80], [1010, '#c9714a', 60]].map(([x, c, h], i) => `<g transform="translate(${x} 600)"><rect x="-28" y="${-h}" width="56" height="${h}" rx="10" fill="${c}" ${L6}/><rect x="-32" y="${-h - 16}" width="64" height="18" rx="4" fill="#3a2416"/>${i === 1 ? `<path d="M-14 ${-h + 24} q 14 -10 26 8 q -6 30 -26 36 q 8 -20 0 -44 Z" fill="#b8261b" stroke="${INK}" stroke-width="3"/>` : ''}<rect x="-28" y="${-h}" width="14" height="${h}" fill="${SH20}"/></g>`).join('')}</g>
  <!-- ساعة حائط ببندول -->
  <g transform="translate(860 240)"><circle r="78" fill="#fffaf0" ${L6}/><circle r="66" fill="none" stroke="#2f6fa8" stroke-width="6"/>
    ${[...Array(12)].map((_, i) => `<circle cx="${f1(Math.sin(i * Math.PI / 6) * 54)}" cy="${f1(-Math.cos(i * Math.PI / 6) * 54)}" r="${i % 3 ? 3 : 6}" fill="${INK}"/>`).join('')}
    <path id="hMin" d="M0 0 V-46" stroke="${INK}" stroke-width="7" stroke-linecap="round"/><path id="hHr" d="M0 0 V-30" stroke="${INK}" stroke-width="9" stroke-linecap="round"/><circle r="8" fill="#e8452e" stroke="${INK}" stroke-width="4"/>
    <g id="pend"><path d="M0 78 V170" stroke="${INK}" stroke-width="5"/><circle cy="180" r="18" fill="#f2c14e" ${L6}/></g></g>
  <!-- مصباح معلّق (الضوء العملي الوحيد) -->
  <g id="lamp"><path d="M540 -900 V30" stroke="${INK}" stroke-width="5"/><path d="M460 110 Q 470 30 540 26 Q 610 30 620 110 Z" fill="#e8452e" ${L6}/><path d="M470 110 h140" stroke="${SH20}" stroke-width="10"/><ellipse cx="540" cy="114" rx="26" ry="12" fill="#fff3c4" ${L6}/></g>`;
// الأرضية
$('floor').innerHTML = `<rect x="-400" y="1712" width="1900" height="400" fill="url(#floorP)"/><path d="M-400 1712 H1500" ${L6}/><rect x="-400" y="1712" width="1900" height="24" fill="${SH20}"/>`;
// الثلاجة (يمين، باب يُفتح بمفصل)
$('fridge').innerHTML = `<g><rect x="1110" y="720" width="330" height="992" rx="30" fill="#bfe3d6" ${L6}/><path d="M1110 1040 H1440" ${L6}/>
  <rect x="1110" y="720" width="60" height="992" fill="${SH20}"/>
  <g id="fIn" opacity="0"><rect x="1122" y="1052" width="306" height="648" fill="#f4fbff" ${L6}/><path d="M1130 1260 H1420 M1130 1460 H1420" stroke="#9fc7d6" stroke-width="8"/>
    <rect x="1170" y="1360" width="56" height="100" rx="10" fill="#fff" ${L6}/><rect x="1240" y="1180" width="70" height="80" rx="8" fill="#ffd95a" ${L6}/></g>
  <g id="fDoor"><rect x="1110" y="1040" width="330" height="672" rx="26" fill="#bfe3d6" ${L6}/><rect x="1136" y="1110" width="20" height="150" rx="10" fill="#8fbfb0" ${L6}/>
    <g transform="translate(1290 1260) rotate(-8)"><rect x="-60" y="-70" width="120" height="140" fill="#fff" stroke="${INK}" stroke-width="4"/><path d="M-36 30 l20 -40 l16 24 l12 -14 l24 30 Z" fill="#7cc25e"/><circle cx="26" cy="-34" r="12" fill="#ffd95a"/></g></g>
  <rect x="1136" y="800" width="20" height="150" rx="10" fill="#8fbfb0" ${L6}/>
  <rect id="fLight" x="1060" y="1040" width="420" height="680" fill="#e9fbff" opacity="0"/></g>`;
// الطاولة أمام سند (تخفي ساقيه جزئياً)
$('table').innerHTML = `<rect x="70" y="1420" width="34" height="292" fill="#a06c3e" ${L6}/><rect x="660" y="1420" width="34" height="292" fill="#a06c3e" ${L6}/>
  <rect x="40" y="1340" width="690" height="34" rx="8" fill="#d9a066" ${L6}/><rect x="52" y="1374" width="666" height="66" fill="#b9814f" ${L6}/>
  <rect x="52" y="1374" width="666" height="20" fill="${SH20}"/><path d="M110 1410 q 60 -8 120 0 M380 1420 q 80 -6 160 2" stroke="#9a6a3e" stroke-width="4" fill="none"/>
  <!-- طبق فراولة -->
  <g transform="translate(175 1348)"><g id="berries">${[[-46, -26], [-14, -36], [20, -28], [46, -22], [-28, -6], [10, -10]].map(([x, y]) => berry(x, y, 1)).join('')}</g>
    <path d="M-80 -16 Q -76 24 0 26 Q 76 24 80 -16 Z" fill="#f6efe2" ${L6}/><path d="M-74 -4 Q 0 14 74 -4" stroke="#2f6fa8" stroke-width="6" fill="none"/></g>
  <!-- لوح تقطيع -->
  <ellipse cx="590" cy="1346" rx="86" ry="14" fill="#e3b77a" ${L6}/>`;
function berry(x, y, s, id = '') { return `<g ${id ? `id="${id}"` : ''} transform="translate(${x} ${y}) scale(${s})"><path d="M0 22 Q -22 4 -18 -10 Q -14 -22 0 -16 Q 14 -22 18 -10 Q 22 4 0 22 Z" fill="#e8452e" stroke="${INK}" stroke-width="4"/>
  <path d="M-10 -16 l4 -8 l6 6 l6 -6 l4 8" fill="#4c9a3c" stroke="${INK}" stroke-width="3" stroke-linejoin="round"/>${[[-8, -4], [6, -6], [-2, 6], [8, 6], [-9, 8]].map(([a, b]) => `<ellipse cx="${a}" cy="${b}" rx="1.6" ry="2.4" fill="#ffe7a0"/>`).join('')}</g>`; }
// الفلفلة الحمراء: شكل كامل ومقضوم
const CHILI = `<path d="M-52 4 Q -40 -18 0 -16 Q 44 -14 60 8 Q 66 20 56 18 Q 30 4 0 10 Q -36 18 -52 4 Z" fill="#e8261d" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
  <path d="M-30 -8 Q 0 -14 34 -6" stroke="#ff8a6a" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M-52 4 Q -64 -6 -70 -22 M-56 -4 q -6 4 -14 2" stroke="#3f8a35" stroke-width="7" fill="none" stroke-linecap="round"/>`;
const CHILI_B = `<path d="M-52 4 Q -40 -18 0 -16 Q 14 -14 20 -10 Q 12 -6 18 0 Q 10 4 16 10 Q 0 10 0 10 Q -36 18 -52 4 Z" fill="#e8261d" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
  <path d="M-52 4 Q -64 -6 -70 -22 M-56 -4 q -6 4 -14 2" stroke="#3f8a35" stroke-width="7" fill="none" stroke-linecap="round"/>`;
const GLASS = `<path d="M-24 -40 L24 -40 L20 34 L-20 34 Z" fill="#eaf6fb" fill-opacity=".85" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
  <path class="milk" d="M-22 -24 L22 -24 L19 32 L-19 32 Z" fill="#fffdf6"/><path d="M-16 -32 V24" stroke="#fff" stroke-width="5" opacity=".8"/>`;
// قطع على الطاولة/في الأيدي
const chiliT = mk('g', {}, 'props', CHILI), chiliTB = mk('g', { opacity: 0 }, 'props', CHILI_B);
const glassT = mk('g', { opacity: 0, transform: 'translate(640 1310)' }, 'props', GLASS);
const sparkleC = mk('g', { opacity: 0 }, 'props', `<path d="M0 -26 L6 -6 L26 0 L6 6 L0 26 L-6 6 L-26 0 L-6 -6 Z" fill="#fff6c8" stroke="${INK}" stroke-width="3"/>`);
const inHand = (arm, x, y, html, r = 0, sc = 1) => mk('g', { opacity: 0, transform: `translate(${x} ${y}) rotate(${r}) scale(${sc})` }, $(arm), html);
const chiliS = inHand('SaR', 492, 1462, CHILI, 96, 1.2), chiliSB = inHand('SaR', 492, 1462, CHILI_B, 96, 1.2);
const glassS = inHand('SaR', 490, 1440, GLASS, 0, 1.15), glassMR = inHand('MaR', 828, 1428, GLASS, 0, 1.15), glassML = inHand('MaL', 612, 1428, GLASS, 0, 1.15);
const berryS = inHand('SaL', 256, 1440, berry(0, 0, 1.6)), berrySB = inHand('SaL', 256, 1440, berry(0, 0, 1.0));
const chiliM = inHand('MaL', 616, 1448, CHILI_B, 96, 1.15);
// إعادة ترتيب: اليد فوق القطعة (القطعة خلف الكفّ = إمساك)
['SaR', 'SaL', 'MaR', 'MaL'].forEach(a => { const g = $(a), hand = g.querySelector('circle'); g.appendChild(hand); });

// =================== إضافات الوجه (داخل رأس كل شخصية: تدور معه) ===================
const headIn = w => $(w + 'H').firstElementChild;
const sFaceEl = headIn('S').querySelector('ellipse[rx="160"]');
const SRED = mk('path', { fill: '#ff3d2e', opacity: .8, 'clip-path': 'url(#sFace)' }); sFaceEl.after(SRED);
const mFaceEl = headIn('M').querySelector('ellipse[rx="156"]');
const MRED = mk('path', { fill: '#ff3d2e', opacity: .7, 'clip-path': 'url(#mFace)' }); mFaceEl.after(MRED);
const STAR = (x, y, s) => `<path transform="translate(${x} ${y}) scale(${s})" d="M0 -26 L6 -6 L26 0 L6 6 L0 26 L-6 6 L-26 0 L-6 -6 Z" fill="#ffe14a" stroke="${INK}" stroke-width="4"/>`;
const SWANT = mk('g', { opacity: 0 }, headIn('S'), STAR(300, 890, 1) + STAR(410, 890, 1) + STAR(250, 820, .6) + STAR(480, 830, .5));
const MWANT = mk('g', { opacity: 0 }, headIn('M'), STAR(650, 905, 1) + STAR(762, 905, 1) + STAR(600, 830, .6) + STAR(835, 840, .5));
const SWEAT = [[214, 840], [528, 850], [250, 760]].map(([x, y]) => mk('path', { d: `M${x} ${y} q -12 20 0 28 q 12 -8 0 -28 Z`, fill: '#9fd8ff', stroke: INK, 'stroke-width': 3, opacity: 0 }, headIn('S')));
const STEAM = [...Array(16)].map((_, i) => mk('circle', { r: 10, fill: '#fff', stroke: '#d9d0c4', 'stroke-width': 3, opacity: 0 }, headIn('S')));
const JETS = [-1, 1].map(s => mk('path', { fill: '#fff', stroke: INK, 'stroke-width': 4, opacity: 0 }, headIn('S')));
const FIRE = mk('g', { opacity: 0 }, headIn('S'), `<path d="M0 60 Q -70 20 -52 -40 Q -40 -80 -18 -110 Q -14 -70 0 -60 Q 10 -120 40 -150 Q 36 -90 56 -60 Q 80 -20 52 30 Q 30 64 0 60 Z" fill="#ff7a1a" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
  <path d="M0 44 Q -36 20 -26 -18 Q -18 -42 -6 -58 Q 0 -30 10 -28 Q 20 -66 34 -84 Q 34 -44 42 -24 Q 50 8 30 30 Q 16 46 0 44 Z" fill="#ffd23f"/>`);
const BULB = mk('g', { opacity: 0 }, headIn('M'), `<g transform="translate(720 610)"><path d="M0 -70 Q 44 -70 44 -26 Q 44 2 22 20 V36 H-22 V20 Q -44 2 -44 -26 Q -44 -70 0 -70 Z" fill="#ffe14a" stroke="${INK}" stroke-width="6"/>
  <rect x="-22" y="36" width="44" height="20" rx="6" fill="#9aa4ad" stroke="${INK}" stroke-width="5"/><path d="M-10 0 l10 -18 l10 18" stroke="${INK}" stroke-width="4" fill="none"/>
  ${[-60, -30, 0, 30, 60].map(a => `<path d="M${f1(Math.sin(a * Math.PI / 180) * 64)} ${f1(-26 - Math.cos(a * Math.PI / 180) * 64)} L${f1(Math.sin(a * Math.PI / 180) * 90)} ${f1(-26 - Math.cos(a * Math.PI / 180) * 90)}" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`).join('')}</g>`);
const GLASSH = mk('g', { opacity: 0 }, headIn('S'), `<g transform="translate(360 1052) rotate(-24) scale(1.7)">${GLASS}</g>`);
const HEARTS = [...Array(5)].map((_, i) => mk('path', { d: 'M0 14 C-26 -4 -14 -26 0 -12 C14 -26 26 -4 0 14Z', fill: '#ff6f91', stroke: INK, 'stroke-width': 3, opacity: 0 }, 'fx'));
const NOTES = [...Array(4)].map((_, i) => mk('path', { d: 'M0 0 V-40 L22 -46 V-12 M0 0 a10 8 0 1 1 -1 -1 M22 -12 a10 8 0 1 1 -1 -1', fill: INK, stroke: INK, 'stroke-width': 5, opacity: 0 }, 'notes'));
// حلقات الحرارة (حركة التوقيع) + خطوط السرعة + غبار
const RINGS = [...Array(4)].map(() => mk('circle', { fill: 'none', stroke: '#ff7a3a', 'stroke-width': 8, opacity: 0 }, 'fx'));
const SPEED = [...Array(7)].map(() => mk('path', { stroke: INK, 'stroke-width': 5, 'stroke-linecap': 'round', opacity: 0 }, 'fx'));
const DUST = [...Array(10)].map(() => mk('circle', { fill: '#f3e3c6', stroke: INK, 'stroke-width': 3, opacity: 0 }, 'fx'));
const GHOST = [0, 1].map(() => mk('use', { href: '#S', opacity: 0 }, 'ghosts'));
const SHAD = { S: mk('ellipse', { cx: 370, cy: 1716, rx: 150, ry: 22, fill: SH20 }, 'shadows'), M: mk('ellipse', { cx: 720, cy: 1716, rx: 140, ry: 20, fill: SH20 }, 'shadows') };

// =================== التوقيت ===================
const T = { grab: .95, bite: 1.7, freeze: 3.6, blast: 4.8, toss: 5.0, land: 5.6, run: [5.2, 9.8], idea: 6.6, fOpen: 8.3, fGrab: 8.6, fClose: 8.85,
  hand: 10.35, drink: [10.9, 12.4], down: 13.0, wag: [14.4, 16.2], berry: 17.4, bbite: 18.0, mWant: 19.0, mGrab: 19.6, mBite: 20.95, no: 20.35 };
const FIRES = [5.95, 7.15, 8.35, 9.4];
// ---- سند ----
const S_X = [[0, 0], [5.2, 0], [5.45, 110], [5.8, 230], [6.2, 120], [6.55, -10], [6.95, 140], [7.35, 245], [7.75, 120], [8.15, -15], [8.6, 150], [9.0, 240], [9.4, 110], [9.8, 90], [12.9, 90], [13.6, 10], [DUR, 10]];
const S_R = [[0, -8], [.2, -4], [.75, -34], [.95, -27], [1.05, -30], [1.5, 138], [1.62, 144], [1.75, 134], [2.2, 30], [4.75, 30], [4.85, 44], [5.0, -112], [5.3, -40], [5.5, 150],
  [9.85, 150], [10.1, -84], [10.35, -80], [10.45, -78], [10.85, 138], [12.45, 138], [12.95, -30], [13.1, -26], [13.5, -6], [14.6, -6], [15.0, 22], [16.6, 22], [16.9, -6], [20.15, -6], [20.35, -132], [20.5, -124], [DUR, -128]];
const S_L = [[0, 8], [5.3, 8], [5.55, 128], [9.85, 128], [10.2, 10], [14.3, 8], [15.0, -22], [16.6, -22], [16.9, 8], [17.05, 34], [17.4, 30], [17.85, -136], [18.0, -142], [18.2, -132],
  [18.6, 8], [20.15, 8], [20.35, 132], [20.5, 124], [DUR, 128]];
// ---- ميراي ----
const M_X = [[0, 330], [7.45, 330], [8.15, 480], [9.0, 480], [9.95, 300], [14.2, 300], [14.6, 255], [18.9, 255], [19.35, 165], [DUR, 165]];
const M_L = [[0, 8], [5.15, 8], [5.3, 120], [5.75, 110], [6.1, 8], [7.4, 8], [9.9, 8], [10.15, 92], [10.4, 88], [10.75, 8], [10.9, -26], [12.7, -26], [13.0, 8], [16.1, 8], [16.3, 58], [16.8, 58], [17.0, 8],
  [17.4, -30], [18.7, -30], [18.9, 8], [19.35, 8], [19.5, 38], [19.65, 34], [20.3, -159], [20.45, -165], [20.6, -156], [20.85, -159], [DUR, -159]];
const M_R = [[0, -8], [5.15, -8], [5.3, -120], [5.75, -110], [6.1, -8], [6.55, -8], [6.7, -168], [7.4, -160], [7.6, -8], [8.1, -8], [8.25, -64], [8.6, -58], [8.9, -8], [10.75, -8], [10.9, 26], [12.7, 26], [13.0, -8],
  [14.3, -8], [14.5, -152], [16.1, -152], [16.4, -8], [17.4, 30], [18.7, 30], [18.9, -8], [DUR, -8]];

// =================== الشخصيات ===================
const CX = { S: 370, M: 720 }, FOOT = 1712, SHO = { S: { L: [282, 1205], R: [462, 1205] }, M: { L: [642, 1212], R: [798, 1212] } }, NECK = { S: [370, 1150], M: [720, 1150] };
const EYE = { S: [375, 905, 912], M: [720, 918, 926] };
function mouth(who, open, smile = 0, wob = 0) {
  const [x0, x1, y] = who === 'S' ? [318, 424, 995] : [676, 764, 1002], cx = (x0 + x1) / 2, w = (x1 - x0) / 2, lo = y + 28 + open * 50 - smile * 10;
  const yy = y + wob * Math.sin(cx);
  $(who + 'M').setAttribute('d', `M${x0} ${yy} Q ${cx} ${f1(lo + 10)} ${x1} ${yy} Q ${cx} ${f1(y + 14 - open * 6 + smile * 6)} ${x0} ${yy} Z`);
  $(who + 'T').setAttribute('d', open > .2 ? `M${cx - w * .5} ${f1(lo - 8)} Q ${cx} ${f1(lo - 22 - open * 8)} ${cx + w * .5} ${f1(lo - 8)} Q ${cx} ${f1(lo + 2)} ${cx - w * .5} ${f1(lo - 8)} Z` : '');
}
function tongueOut(who, k, t) {   // لسان متدلٍّ يرفرف من الحرارة
  if (k < .05) return; const [x0, x1, y] = [318, 424, 995], cx = (x0 + x1) / 2, flap = 10 * Math.sin(t * 22);
  $(who + 'T').setAttribute('d', `M${cx - 26} ${y + 60} Q ${f1(cx - 30 + flap)} ${f1(y + 60 + 70 * k)} ${f1(cx + flap)} ${f1(y + 64 + 78 * k)} Q ${f1(cx + 30 + flap)} ${f1(y + 60 + 70 * k)} ${cx + 26} ${y + 60} Z`);
}
function blinkK(t, seed) { const per = 3.1 + rnd(seed) * .9, ph = ((t + rnd(seed, 2) * per) % per);
  if (ph < .11) return 1 - .92 * sm(ph / .11); if (ph < .15) return .08; if (ph < .34) return .08 + .92 * eout((ph - .15) / .19); return 1; }
function place(who, t, a) {   // a: {x, lift, lean, tilt, L, R, look, lookY, mo, smile, eyeC (0 مفتوحة ← 1 مغمضة), shock, sq}
  const cx = CX[who], late = a.lateLean ?? a.lean, sy = 1 - (a.sq || 0) + .011 * wave(t, 2.6, who === 'S' ? 0 : .4), sx = 1 / Math.pow(sy, .6);
  const X = a.x + 4 * wave(t, 4.6, who === 'S' ? 0 : .5);
  $(who).setAttribute('transform', `translate(${f1(X)} ${f1(-a.lift)}) translate(${cx} ${FOOT}) rotate(${f1(a.lean)}) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(${-cx} ${-FOOT})`);
  const sh = SHAD[who], k = Math.max(.35, 1 - a.lift / 260); sh.setAttribute('cx', f1(cx + X)); sh.setAttribute('rx', f1((who === 'S' ? 150 : 140) * k)); sh.setAttribute('opacity', k.toFixed(2));
  armLayer(who + 'aL', a.L); armLayer(who + 'aR', a.R);
  $(who + 'aL').setAttribute('transform', `rotate(${f1(a.L)} ${SHO[who].L[0]} ${SHO[who].L[1]})`);
  $(who + 'aR').setAttribute('transform', `rotate(${f1(a.R)} ${SHO[who].R[0]} ${SHO[who].R[1]})`);
  $(who + 'H').setAttribute('transform', `rotate(${f1(a.tilt - .45 * late)} ${NECK[who][0]} ${NECK[who][1]})`);
  const [ex, ey, py] = EYE[who], bl = blinkK(t, who === 'S' ? 3 : 8), eyS = Math.min(bl, lerp(1, .1, a.eyeC || 0)) * (1 + .2 * (a.shock || 0));
  $(who + 'E').setAttribute('transform', `translate(${ex} ${ey}) scale(${(1 + .1 * (a.shock || 0)).toFixed(3)} ${eyS.toFixed(3)}) translate(${-ex} ${-ey})`);
  const ps = 1 - .32 * (a.shock || 0);
  $(who + 'P').setAttribute('transform', `translate(${f1(a.look * 14)} ${f1((a.lookY || 0) * 10)}) translate(${ex} ${py}) scale(${ps.toFixed(3)}) translate(${-ex} ${-py})`);
  mouth(who, a.mo, a.smile || 0);
}
// الذراع المرفوعة فوق الكتف تُرسم أمام الرأس (وإلا تختفي خلفه)
const ARMREF = {}; ['SaL', 'SaR', 'MaL', 'MaR'].forEach(id => { ARMREF[id] = $(id).nextSibling; });
let DRINK = false;
function armLayer(id, rot) { const g = $(id), par = g.parentNode, front = Math.abs(rot) > 100 && !(DRINK && id === 'SaR');
  if (front && par.lastElementChild !== g) par.appendChild(g); else if (!front && g.nextSibling !== ARMREF[id]) par.insertBefore(g, ARMREF[id]); }
const vel = (keys, t) => (K(keys, t + .04) - K(keys, t - .04)) / .08;
function sanad(t) {
  const a = { x: K(S_X, t), L: K(S_L, t), R: K(S_R, t), lift: 0, lean: 0, tilt: 0, look: .9, lookY: .5, mo: .1, smile: .4, eyeC: 0, shock: 0, sq: 0 };
  const run = seg(t, T.run[0], T.run[0] + .2) * (1 - seg(t, T.run[1] - .2, T.run[1])), v = vel(S_X, t);
  // البداية: عينان لامعتان على الفلفلة، يلعق شفتيه
  a.mo = K([[0, .3], [.6, .15], [1.25, .2], [1.55, .95], [1.7, .05], [3.2, .05], [3.6, 0], [4.6, .5], [5.2, .9], [9.9, .9], [10.9, .55], [12.4, .55], [12.6, .3], [13.0, .2], [17.7, .2], [17.9, .8], [18.0, .05], [20.3, .1], [20.45, 1], [DUR, 1]], t);
  if (t > T.bite && t < 3.25) a.mo = .06 + .3 * Math.abs(Math.sin((t - T.bite) * 11));                                    // مضغ سعيد
  if (t > T.bbite && t < 18.9) a.mo = .06 + .25 * Math.abs(Math.sin((t - T.bbite) * 10));
  a.eyeC = K([[0, 0], [1.85, 0], [2.0, .92], [3.2, .92], [3.45, .3], [3.6, 0], [10.95, 0], [11.2, .85], [12.5, .85], [12.9, .45], [14.2, .45], [14.5, 0], [18.05, 0], [18.2, .9], [18.8, .9], [19.0, 0]], t);
  a.shock = K([[3.55, 0], [3.62, 1.15], [3.85, 1], [4.6, 1], [5.2, .7], [9.9, .7], [10.3, .3], [10.9, 0], [20.3, 0], [20.38, 1.15], [20.55, 1], [DUR, 1]], t);
  a.look = K([[0, .9], [3.3, .9], [3.6, 0], [10.0, .6], [10.4, 1], [10.8, 0], [12.9, 0], [13.6, .9], [16.9, .9], [17.1, -.7], [17.4, -.6], [17.8, 0], [19.0, 0], [19.3, 1], [DUR, 1]], t);
  a.lookY = K([[0, .6], [1.2, .2], [3.6, 0], [14.4, 0], [15.0, .5], [16.6, .5], [16.9, 0], [17.1, .6], [17.6, 0], [19.3, .2], [DUR, .2]], t);
  a.smile = K([[0, .5], [3.4, .5], [3.6, 0], [12.9, 0], [13.2, .6], [14.4, .6], [14.7, 0], [16.6, 0], [17.0, .6], [19.8, .6], [20.2, 0], [DUR, 0]], t);
  // التأخير المضحك: «ممم» بهزّة رأس سعيدة، ثم تجمّد وقفزة صغيرة
  a.tilt = K([[1.8, 0], [2.3, 6], [2.8, -5], [3.2, 4], [3.55, 0]], t) + 2.2 * wave(t, 4.4, .2);
  a.lift = 60 * bump(t, 3.72, .1) + run * 72 * Math.abs(Math.sin((t - T.run[0]) * Math.PI / .26)) + 130 * Math.max(0, Math.sin(clamp((t - T.no) / .5) * Math.PI)) * (t < T.no + .5 ? 1 : 0);
  a.sq = -.06 * bump(t, 3.72, .08) + .1 * bump(t, 3.6, .05) + run * .07 * Math.cos((t - T.run[0]) * TAU / .26) + .09 * bump(t, T.no - .05, .06) - .07 * bump(t, T.no + .2, .12);
  a.lean = clamp(v * .028, -14, 14) * run + K([[10.8, 0], [11.1, -7], [12.4, -7], [12.8, 0], [13.0, 0], [13.4, 6], [14.2, 2], [14.5, 0]], t);
  a.lateLean = clamp(vel(S_X, t - .11) * .028, -14, 14) * run;
  // تهوية الفم باليدين أثناء الركض (طبقة فوق الوضعية)
  const fan = run * (1 - seg(t, 9.6, 9.85)); a.L += fan * 30 * Math.sin(t * 13); a.R += fan * 22 * Math.sin(t * 19 + 1.6);
  // يهزّ رأسه خجلاً (يوافق ميراي)
  if (t > 15.0 && t < 16.6) a.tilt += 5 * Math.sin((t - 15) * 9) * Math.sin(seg(t, 15, 16.6) * Math.PI);
  if (t > 16.6 && t < 17.0) a.tilt += 6 * Math.sin((t - 16.6) * 16) * (1 - seg(t, 16.6, 17));   // إيماءة «نعم»
  // خمول الذراعين
  a.L += 3 * wave(t, 3.0, .1) * (1 - run); a.R += 3 * wave(t, 2.7, .55) * (1 - run);
  place('S', t, a); if (fan > .2) tongueOut('S', fan * (.6 + .4 * Math.sin(t * 7)), t);
  return a;
}
function mirai(t) {
  const a = { x: K(M_X, t), L: K(M_L, t), R: K(M_R, t), lift: 0, lean: 0, tilt: 0, look: 1, lookY: 0, mo: .1, smile: .5, eyeC: 0, shock: 0, sq: 0 };
  const walk = seg(t, 7.45, 7.6) * (1 - seg(t, 8.05, 8.15)) + seg(t, 9.0, 9.1) * (1 - seg(t, 9.85, 9.95)) + seg(t, 14.2, 14.3) * (1 - seg(t, 14.5, 14.6)) + seg(t, 18.9, 19.0) * (1 - seg(t, 19.25, 19.35));
  // تدندن مغمضة العينين وتتمايل (لا ترى ما يحدث)
  const hum = 1 - seg(t, 4.9, 5.1);
  a.eyeC = .88 * hum + K([[10.9, 0], [11.0, 0], [12.7, 0]], t);
  a.tilt = hum * 7 * Math.sin(t * TAU / 1.04) + 2 * wave(t, 4, .3) + K([[14.3, 0], [14.45, 0]], t);
  a.x += hum * 10 * Math.sin(t * TAU / 2.08);
  a.mo = K([[0, .22], [4.9, .22], [5.2, .9], [5.7, .6], [6.1, .2], [6.6, .5], [7.2, .2], [10.9, .3], [12.7, .3], [13.0, .15], [14.4, .3], [16.2, .3], [16.5, .15], [17.4, .7], [18.7, .7], [18.9, .15], [19.6, .3], [20.4, .85], [20.85, .85], [20.95, .02], [DUR, .02]], t);
  if (t > T.mBite && t < DUR) a.mo = .04 + .22 * Math.abs(Math.sin((t - T.mBite) * 11)) * (1 - seg(t, 21.2, 21.3));
  a.shock = K([[5.05, 0], [5.15, 1.1], [5.6, .8], [6.2, 0], [21.2, 0], [21.32, 1.15], [21.45, 1], [DUR, 1]], t);
  a.look = K([[0, 1], [4.95, 1], [5.1, -1], [5.9, -1], [6.1, -.6], [6.35, -1], [6.55, 0], [7.4, 0], [7.55, 1], [9.0, 1], [9.15, -1], [16.1, -1], [16.3, -.8], [19.0, -.8], [19.4, -.5], [20.3, 0], [DUR, 0]], t);
  a.lookY = K([[5.8, 0], [5.95, .8], [6.2, .8], [6.35, 0], [16.1, 0], [16.3, .8], [16.8, .8], [17.0, 0], [18.9, 0], [19.0, .8], [19.7, .6], [20.2, 0]], t);
  a.smile = K([[0, .7], [4.9, .7], [5.0, 0], [6.6, 0], [6.7, .7], [7.4, .7], [10.9, 0], [12.7, 0], [13.0, .7], [14.3, .7], [14.4, 0], [16.2, 0], [16.6, .6], [20.9, .6], [21.2, 0], [DUR, 0]], t);
  // قفزة دهشة، ثم فكرة (مصباح) بقفزة صغيرة
  a.lift = 70 * Math.max(0, Math.sin(clamp((t - 5.12) / .42) * Math.PI)) + 34 * Math.max(0, Math.sin(clamp((t - 6.62) / .3) * Math.PI)) + walk * 14 * Math.abs(Math.sin(t * Math.PI / .22));
  a.sq = .08 * bump(t, 5.08, .05) - .07 * bump(t, 5.3, .1) + .1 * bump(t, 5.56, .05);
  a.lean = clamp(vel(M_X, t) * .02, -10, 10) + K([[10.9, 0], [11.1, -4], [12.7, -4], [12.9, 0]], t);
  a.lateLean = clamp(vel(M_X, t - .11) * .02, -10, 10);
  // «لا لا» بإصبع يهتز ورأس يهتز
  if (t > T.wag[0] + .1 && t < T.wag[1]) { const k = Math.sin(seg(t, T.wag[0] + .1, T.wag[1]) * Math.PI); a.R += 16 * Math.sin(t * 24) * k; a.tilt += 7 * Math.sin(t * 13) * k; }
  // تصفيق لسند وهو يأكل الفراولة
  if (t > 17.4 && t < 18.7) { const c = Math.max(0, Math.sin((t - 17.4) * TAU / .36)); a.L -= 14 * c; a.R += 14 * c; }
  a.L += 3 * wave(t, 3.2, .3); a.R += 3 * wave(t, 2.9, .8);
  place('M', t, a);
  return a;
}

// =================== المؤثرات ===================
function props(t, s, m) {
  const has = (a, b) => t >= a && t < b ? 1 : 0;
  // الفلفلة: على اللوح ← في يد سند ← مقضومة ← تطير وتستقر على طرف الطاولة ← في يد ميراي
  chiliT.setAttribute('transform', `translate(590 1326) rotate(-6) scale(${f1(1 + .08 * Math.sin(t * 6) * (t < .9 ? 1 : 0))})`); chiliT.setAttribute('opacity', has(0, T.grab));
  chiliS.setAttribute('opacity', has(T.grab, T.bite)); chiliSB.setAttribute('opacity', has(T.bite, T.toss));
  let cx, cy, cr;
  if (t < T.toss) { cx = 660; cy = 1328; cr = 0; } else if (t < T.land) { const k = seg(t, T.toss, T.land); cx = lerp(470 + s.x, 662, k); cy = lerp(1040, 1328, k) - 300 * Math.sin(k * Math.PI); cr = 720 * k; } else { cx = 662; cy = 1328 - 18 * Math.max(0, Math.sin(seg(t, T.land, T.land + .25) * Math.PI)); cr = 8; }
  chiliTB.setAttribute('transform', `translate(${f1(cx)} ${f1(cy)}) rotate(${f1(cr)})`); chiliTB.setAttribute('opacity', has(T.toss, T.mGrab));
  chiliM.setAttribute('opacity', has(T.mGrab, DUR + 1));
  // لمعان الفلفلة (خطّاف الثانية الأولى) ولمعان عند رغبة ميراي
  const sp = bump(t, .25, .18) + bump(t, T.mWant + .1, .18); sparkleC.setAttribute('opacity', f1(clamp(sp)));
  sparkleC.setAttribute('transform', `translate(${t < 5 ? 620 : 690} ${t < 5 ? 1300 : 1300}) rotate(${f1(t * 200)}) scale(${f1(.4 + clamp(sp))})`);
  // الحليب: من الثلاجة بيد ميراي اليمنى ← اليسرى ← يد سند (يشرب ويقلّ) ← على الطاولة فارغاً
  glassMR.setAttribute('opacity', has(T.fGrab, 9.35)); glassML.setAttribute('opacity', has(9.35, T.hand)); glassS.setAttribute('opacity', has(T.hand, T.down) * (t > 10.8 && t < 12.55 ? 0 : 1)); GLASSH.setAttribute('opacity', t > 10.8 && t < 12.55 ? 1 : 0); glassT.setAttribute('opacity', has(T.down, DUR + 1));
  const lvl = 1 - seg(t, T.drink[0], T.drink[1]), top = lerp(30, -24, lvl);
  [glassS, glassT, GLASSH].forEach(g => g.querySelector('.milk').setAttribute('d', `M-22 ${f1(top)} L22 ${f1(top)} L19 32 L-19 32 Z`));
  glassT.querySelector('.milk').setAttribute('opacity', 0);
  // الفراولة: من الطبق إلى يد سند ← قضمة ← تُؤكل
  berryS.setAttribute('opacity', has(T.berry, T.bbite)); berrySB.setAttribute('opacity', has(T.bbite, 18.55));
  $('berries').lastElementChild.setAttribute('opacity', t < T.berry ? 1 : 0);
  // الثلاجة: باب يُفتح (تمهيد صغير ثم انفتاح) وضوء بارد
  const op = sm(seg(t, T.fOpen, T.fOpen + .25)) * (1 - sm(seg(t, T.fClose, T.fClose + .18)));
  $('fDoor').setAttribute('transform', `translate(1110 0) scale(${(1 - .82 * op).toFixed(3)} 1) translate(-1110 0)`);
  $('fIn').setAttribute('opacity', f1(op)); $('fLight').setAttribute('opacity', f1(op * .35));
}
function effects(t, s, m) {
  // الفيضان الأحمر: سائل يعلو الوجه بسطح متموّج (حركة التوقيع)
  const red = K([[3.8, 0], [4.75, 1], [10.85, 1], [12.4, 0]], t), y = lerp(1080, 690, red);
  let d = `M180 ${f1(y)}`; for (let x = 180; x <= 560; x += 20) d += ` L${x} ${f1(y + 9 * Math.sin(x * .05 + t * 9) * (red > 0 && red < 1 ? 1 : .4))}`;
  SRED.setAttribute('d', d + ' L560 1100 L180 1100 Z'); SRED.setAttribute('opacity', f1(.8 * clamp(red * 3)));
  const mr = K([[21.3, 0], [DUR, .35]], t), my = lerp(1080, 690, mr);
  MRED.setAttribute('d', `M540 ${f1(my)} L900 ${f1(my + 6 * Math.sin(t * 9))} L900 1100 L540 1100 Z`); MRED.setAttribute('opacity', f1(clamp(mr * 4) * .7));
  // حلقات حرارة تتّسع من رأس سند لحظة الانفجار + خلفية تسخن
  const hx = 370 + s.x, hy = 960 - s.lift;
  RINGS.forEach((e, i) => { const k = seg(t, T.blast - .1 + i * .12, T.blast + .75 + i * .12); e.setAttribute('cx', f1(hx)); e.setAttribute('cy', f1(hy)); e.setAttribute('r', f1(120 + 700 * eout(k))); e.setAttribute('opacity', f1(k > 0 && k < 1 ? (1 - k) * .9 : 0)); e.setAttribute('stroke-width', f1(16 * (1 - k) + 2)); });
  $('heat').setAttribute('opacity', f1(red * (.1 + .05 * Math.sin(t * 8)) + .25 * bump(t, T.blast, .12)));
  $('flash').setAttribute('opacity', f1(.35 * bump(t, T.blast, .07) + .5 * bump(t, T.bite, .04)));
  // بخار من الأذنين (نفثات) + نفاثتان عند الانفجار
  const st = K([[4.55, 0], [4.8, 1], [9.9, 1], [11.0, .5], [12.4, .15], [12.7, 0]], t) + 1.4 * bump(t, 12.62, .1);
  STEAM.forEach((e, i) => { const side = i % 2 ? 1 : -1, per = .62, ph = ((t + rnd(i) * per) % per) / per, ex = side > 0 ? 512 : 228;
    e.setAttribute('cx', f1(ex + side * (20 + 120 * ph))); e.setAttribute('cy', f1(900 - 150 * ph - 30 * rnd(i, 2))); e.setAttribute('r', f1(10 + 30 * ph)); e.setAttribute('opacity', f1(clamp(st) * (1 - ph) * .95)); });
  JETS.forEach((e, i) => { const side = i ? 1 : -1, k = clamp(bump(t, T.blast + .1, .2) * 1.3 + .35 * clamp(st) * (t < 10 ? 1 : 0)) * (1 + .15 * Math.sin(t * 40)), ex = side > 0 ? 540 : 200;
    e.setAttribute('d', `M${ex} 890 L${f1(ex + side * 170 * k)} ${f1(850 - 60 * k)} L${f1(ex + side * 180 * k)} ${f1(905 - 20 * k)} L${ex} 920 Z`); e.setAttribute('opacity', f1(k > .05 ? 1 : 0)); });
  SWEAT.forEach((e, i) => { const per = .9, ph = ((t + i * .3) % per) / per, on = seg(t, 4.0, 4.3) * (1 - seg(t, 10.5, 11)); e.setAttribute('transform', `translate(0 ${f1(60 * ph * ph)})`); e.setAttribute('opacity', f1(on * (1 - ph))); });
  // نَفَس النار: تمهيد (انتفاخ الخدّين) ثم كرة لهب تكبر وتتلاشى
  let fi = 0, fk = 0; FIRES.forEach(x => { const k = (t - x) / .45; if (k >= 0 && k < 1) { fi = 1; fk = k; } });
  FIRE.setAttribute('opacity', f1(fi * (fk < .75 ? 1 : (1 - fk) * 4))); FIRE.setAttribute('transform', `translate(371 ${f1(1050 - 60 * fk)}) scale(${f1(.3 + 1.1 * eout(fk))})`);
  // عيون لامعة (رغبة) لسند في البداية وعند الفراولة، ولميراي في النهاية
  const sw = K([[0, 1], [1.3, 1], [1.5, 0], [16.95, 0], [17.1, 1], [17.8, 1], [17.95, 0]], t), mw = K([[18.95, 0], [19.1, 1], [20.2, 1], [20.4, 0]], t);
  SWANT.setAttribute('opacity', f1(sw)); MWANT.setAttribute('opacity', f1(mw));
  [SWANT, MWANT].forEach((g, j) => [...g.children].forEach((p, i) => { const base = p.getAttribute('transform').replace(/ rotate\(.*$/, ''); p.setAttribute('transform', `${base} rotate(${f1(t * 140 * (i % 2 ? 1 : -1))})`); }));
  // المصباح (فكرة ميراي): ظهور بتجاوز
  const bk = seg(t, T.idea, T.idea + .3); BULB.setAttribute('opacity', f1(t > T.idea && t < 7.5 ? 1 - seg(t, 7.3, 7.5) : 0));
  BULB.setAttribute('transform', `translate(720 640) scale(${f1(lerp(.6, 1, eout(bk)) + .08 * Math.sin(bk * Math.PI) )}) translate(-720 -640)`);
  // قلوب عند أكل الفراولة
  HEARTS.forEach((e, i) => { const k = seg(t, T.bbite + .1 + i * .15, T.bbite + 1.3 + i * .15); e.setAttribute('opacity', f1(k > 0 && k < 1 ? 1 - k : 0));
    e.setAttribute('transform', `translate(${f1(370 + s.x + (i - 2) * 50 + 20 * Math.sin(k * 6 + i))} ${f1(880 - 260 * k)}) scale(${f1(.8 + .5 * Math.sin(k * Math.PI))})`); });
  // نوتات دندنة ميراي
  NOTES.forEach((e, i) => { const per = 1.2, ph = ((t + i * .3) % per) / per, on = 1 - seg(t, 4.8, 5.05); e.setAttribute('opacity', f1(on * Math.sin(ph * Math.PI)));
    e.setAttribute('transform', `translate(${f1(1080 + m.x - 330 + 40 * ph + i * 20)} ${f1(820 - 160 * ph)}) rotate(${f1(12 * Math.sin(ph * 6))}) scale(.9)`); });
  // ساكوغا الركض: خطوط سرعة + صورتان ظلّيتان متأخرتان (onion skin) + غبار الأقدام
  const run = seg(t, T.run[0], T.run[0] + .15) * (1 - seg(t, T.run[1] - .2, T.run[1])), v = vel(S_X, t), spd = clamp(Math.abs(v) / 500) * run;
  SPEED.forEach((e, i) => { const y = 1050 + i * 70 - s.lift * .5, x = 370 + s.x - Math.sign(v || 1) * (200 + 40 * (i % 3)); e.setAttribute('d', `M${f1(x)} ${f1(y)} h${f1(-Math.sign(v || 1) * (90 + 60 * rnd(i)))}`); e.setAttribute('opacity', f1(spd * .8)); });
  GHOST.forEach((g, i) => { const lag = (i + 1) * .07, dx = K(S_X, t - lag) - s.x; g.setAttribute('transform', `translate(${f1(dx)} 0)`); g.setAttribute('opacity', f1(spd * (i ? .12 : .22))); });
  DUST.forEach((e, i) => { const per = .26, rt = Math.max(0, t - T.run[0]), n = Math.floor(rt / per), ph = (rt / per) % 1, on = run;
    const x0 = 370 + K(S_X, T.run[0] + n * per) + (i % 2 ? 50 : -50); e.setAttribute('cx', f1(x0 + (i % 2 ? 1 : -1) * 60 * ph)); e.setAttribute('cy', f1(1708 - 30 * ph)); e.setAttribute('r', f1(8 + 20 * ph + 4 * (i % 3))); e.setAttribute('opacity', f1(on * (1 - ph) * .9 * (i < 4 ? 1 : 0))); });
  // عالم حيّ: بندول، نبتة، غيمة، مصباح
  $('pend').setAttribute('transform', `rotate(${f1(14 * Math.sin(t * TAU / 1.4))} 0 78)`); $('hMin').setAttribute('transform', `rotate(${f1(t * 6)})`); $('hHr').setAttribute('transform', `rotate(${f1(120 + t * .5)})`);
  $('leaves').setAttribute('transform', `rotate(${f1(2.5 * wave(t, 3.3))} 0 -70)`); $('cloud1').setAttribute('transform', `translate(${f1(20 * wave(t, 9))} 0)`);
  $('lamp').setAttribute('transform', `rotate(${f1(1.2 * wave(t, 3.8) + 4 * bump(t, T.blast, .3) * Math.sin(t * 20))} 540 -900)`);
}

function seek(T0) {
  const t = clamp(T0, 0, DUR);
  const shake = 10 * bump(t, T.blast, .15) + 6 * bump(t, T.no + .2, .12) + 4 * bump(t, T.mBite + .25, .1), drift = 8 * wave(t, 14);
  // كاميرا بعيدة ثابتة الحجم (لا زوم)، انزلاق خفيف، اهتزاز في لحظات الذروة فقط
  $('cam').setAttribute('transform', `translate(${f1(540 + drift + shake * Math.sin(t * 61))} ${f1(1760 + shake * .6 * Math.sin(t * 47))}) scale(.72) translate(-540 -1760)`);
  DRINK = t > 10.8 && t < 12.55; const s = sanad(t), m = mirai(t); props(t, s, m); effects(t, s, m);
  return true;
}
(function tex() { const c = document.createElement('canvas'); c.width = 540; c.height = 960; const x = c.getContext('2d'), im = x.createImageData(540, 960);
  for (let i = 0; i < im.data.length; i += 4) { const v = 170 + rnd(i * .37) * 85; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  x.putImageData(im, 0, 0); $('tex').setAttribute('href', c.toDataURL()); })();
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
