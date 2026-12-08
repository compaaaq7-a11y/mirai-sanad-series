// «سند وميراي في حديقة الحيوانات» — 40 ث، أسلوب «صلصال ناعم». بلا كلام ولا كتابة: الحركة والتعابير تحكي.
// البوابة تنفتح ← زرافة تلحس شعر سند ← فيل يرشّ الماء (ميراي تنحني) فيظهر قوس قزح ← قرد يخطف موزة سند وميراي تقاسمه موزتها
// ← بطاريق يقلّدها الطفلان ← أسد نائم يتثاءب بزئير فيتعانقان ثم يضحكان ← رجوع سريع للبوابة (حلقة تلتفّ على البداية).
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = p => { p = clamp(p); return p * p * (3 - 2 * p); }, lerp = (a, b, p) => a + (b - a) * p;
const seg = (t, a, b) => clamp((t - a) / (b - a)), eob = p => { p = clamp(p); const c = 1.7; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const eio = p => { p = clamp(p); return p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
function rnd(s) { s >>>= 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const EX = 170, DUR = 40, BPM = 108, BEAT = 60 / BPM, K = 0.42, GY = 1585, SX = 250, MX = 430;
const PAL = ['#ff8a7a', '#ffd36e', '#4cc3b5', '#c9b6ff', '#7fd0f2', '#ff9ec7'];
const f1 = n => (+n).toFixed(1);
// ---------- الكاميرا: محطات على خط واحد، والطفلان يمشيان والعالم يمرّ ----------
const ST = [0, 1400, 2800, 4200, 5600, 7000];
const CAM = [[0, 0], [2.4, 0], [5.0, 1400], [11.0, 1400], [13.4, 2800], [20.0, 2800], [22.4, 4200], [28.2, 4200], [30.2, 5600], [34.6, 5600], [36.0, 7000], [38.9, 7000], [39.9, 0], [40, 0]];
function camAt(t) { for (let i = 0; i < CAM.length - 1; i++) { const [a, x0] = CAM[i], [b, x1] = CAM[i + 1]; if (t >= a && t <= b) { const k = (i === CAM.length - 3) ? eio(seg(t, a, b)) : sm(seg(t, a, b)); return lerp(x0, x1, k); } } return 0; }
const walking = t => [[2.4, 5.0], [11.0, 13.4], [20.0, 22.4], [28.2, 30.2], [34.6, 36.0]].find(([a, b]) => t > a && t < b);
// ---------- العالم ----------
const R = rnd(11);
function cloud(x, y, s) { return `<g transform="translate(${x} ${y}) scale(${s})" filter="url(#clay)"><ellipse cx="0" cy="30" rx="120" ry="44" fill="#fffdf8"/><circle cx="-50" cy="8" r="52" fill="#fffdf8"/><circle cx="25" cy="-8" r="66" fill="#fffdf8"/><circle cx="85" cy="22" r="42" fill="#fffdf8"/></g>`; }
function tree(x, y, s, c1, c2) { return `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-14" y="-170" width="28" height="170" rx="12" fill="#b07a4c" filter="url(#claySm)"/><g filter="url(#clay)"><circle cx="0" cy="-230" r="95" fill="${c1}"/><circle cx="-62" cy="-180" r="62" fill="${c2}"/><circle cx="64" cy="-185" r="58" fill="${c2}"/></g></g>`; }
function bush(x, y, s, c) { return `<g transform="translate(${x} ${y}) scale(${s})" filter="url(#clay)"><circle cx="-40" cy="-30" r="42" fill="${c}"/><circle cx="10" cy="-48" r="52" fill="${c}"/><circle cx="58" cy="-28" r="40" fill="${c}"/><rect x="-80" y="-30" width="176" height="30" rx="15" fill="${c}"/></g>`; }
function flower(x, y, c) { return `<g transform="translate(${x} ${y})" filter="url(#claySm)"><path d="M0 0 V-34" stroke="#5aa860" stroke-width="7"/>${[0, 72, 144, 216, 288].map(a => `<circle cx="${Math.cos(a * Math.PI / 180) * 13}" cy="${-40 + Math.sin(a * Math.PI / 180) * 13}" r="11" fill="${c}"/>`).join('')}<circle cx="0" cy="-40" r="8" fill="#ffd36e"/></g>`; }
function buildWorld() {
  let s = `<circle cx="0" cy="0" r="230" fill="url(#clSunGlow)" id="sunGlow"/><g id="sunG" filter="url(#clay)"><circle cx="0" cy="0" r="88" fill="#ffd25e"/></g>`;
  let c = ''; for (let i = 0; i < 9; i++) c += cloud(i * 520 + R() * 200, 220 + R() * 420, .7 + R() * .5);
  $('sky').innerHTML = s + `<g id="clouds">${c}</g>`;
  let f = ''; for (let i = -2; i < 16; i++) { const x = i * 300; f += `<ellipse cx="${x}" cy="1330" rx="${260 + R() * 80}" ry="${170 + R() * 90}" fill="${i % 2 ? '#b9cdf2' : '#c8c2f0'}"/>`; }
  for (let i = -2; i < 16; i++) { const x = i * 300 + 150; f += `<ellipse cx="${x}" cy="1400" rx="${220 + R() * 60}" ry="${120 + R() * 60}" fill="${i % 2 ? '#a9dcc0' : '#bfe6c8'}"/>`; }
  $('far').innerHTML = `<g id="farG">${f}</g>`;
  let m = ''; for (let i = -2; i < 30; i++) { const x = i * 330 + R() * 120; m += tree(x, 1470 - R() * 30, .7 + R() * .35, ['#6cc08a', '#7fd09a', '#5cb47e'][i % 3], ['#5aa877', '#6cbf88', '#4e9f6c'][i % 3]); }
  $('mid').innerHTML = `<g id="midG">${m}</g>`;
  let g = `<rect x="-800" y="1460" width="10400" height="600" fill="url(#clGrass)"/><path d="M-800 1548 Q 4000 1530 9600 1548 V1650 Q 4000 1670 -800 1650 Z" fill="url(#clPath)"/>`;
  for (let i = 0; i < 260; i++) { const x = -600 + i * 38 + R() * 20, y = 1560 + R() * 80; g += `<ellipse cx="${f1(x)}" cy="${f1(y)}" rx="${f1(4 + R() * 6)}" ry="${f1(3 + R() * 3)}" fill="#e2c08a" opacity=".7"/>`; }
  for (let i = 0; i < 44; i++) { const x = -600 + i * 230 + R() * 80; if (ST.some(p => Math.abs(x - p - 750) < 330)) continue; g += bush(x, 1500, .8 + R() * .4, ['#7cc88a', '#8fd49a', '#6ab87c'][i % 3]); }
  for (let i = 0; i < 70; i++) g += flower(-600 + i * 140 + R() * 90, 1700 + R() * 160, PAL[i % 6]);
  $('ground').innerHTML = `<g id="groundG">${g}</g>`;
  let n = ''; for (let i = 0; i < 60; i++) { const x = -800 + i * 190 + R() * 60; n += `<g transform="translate(${f1(x)} ${f1(1890 + R() * 40)})" filter="url(#clay)"><ellipse cx="0" cy="0" rx="${f1(70 + R() * 40)}" ry="${f1(50 + R() * 20)}" fill="${['#69b874', '#7cc683', '#5aa86a'][i % 3]}"/></g>`; }
  $('near').innerHTML = `<g id="nearG">${n}</g>`;
  // المحطات: خلف الطفلين (back) وأمامهما (front)
  const EXo = i => i === 2 ? ` transform="translate(${EX} 0)"` : '';
  $('back').innerHTML = ST.map((p, i) => `<g id="b${i}"><g${EXo(i)}>${[gateB, giraffeB, elephantB, monkeyB, penguinB, lionB][i]()}</g></g>`).join('');
  $('front').innerHTML = ST.map((p, i) => `<g id="f${i}"><g${EXo(i)}>${[() => '', giraffeF, elephantF, monkeyF, () => '', () => ''][i]()}</g></g>`).join('');
}
// ---------- البوابة ----------
function gateB() {
  const bars = x0 => [...Array(5)].map((_, i) => `<rect x="${x0 + 22 + i * 40}" y="1080" width="16" height="470" rx="8" fill="#4cc3b5"/>`).join('');
  return `${tree(1000, 1500, 1.2, '#6cc08a', '#5aa877')}${tree(40, 1480, 1.0, '#7fd09a', '#6cbf88')}
  <g filter="url(#clay)"><rect x="300" y="880" width="96" height="700" rx="30" fill="#ff8a7a"/><rect x="860" y="880" width="96" height="700" rx="30" fill="#ff8a7a"/>
  <path d="M300 930 Q 628 600 956 930 L 956 1010 Q 628 700 300 1010 Z" fill="#ffd36e"/>
  <circle cx="348" cy="860" r="52" fill="#ff9ec7"/><circle cx="908" cy="860" r="52" fill="#ff9ec7"/></g>
  <g filter="url(#clay)" transform="translate(628 700)"><circle r="88" fill="#e0823a"/>${[...Array(12)].map((_, i) => `<circle cx="${Math.cos(i * Math.PI / 6) * 80}" cy="${Math.sin(i * Math.PI / 6) * 80}" r="30" fill="#e0823a"/>`).join('')}<circle r="62" fill="#f7c66a"/></g>
  <g transform="translate(628 700)"><circle cx="-22" cy="-12" r="9" fill="#2b1d14"/><circle cx="22" cy="-12" r="9" fill="#2b1d14"/><circle cx="-19" cy="-15" r="3" fill="#fff"/><circle cx="25" cy="-15" r="3" fill="#fff"/><path d="M-10 10 L10 10 L0 20 Z" fill="#8a4b2a"/><path d="M-18 28 Q 0 40 18 28" stroke="#8a4b2a" stroke-width="5" fill="none" stroke-linecap="round"/></g>
  <g filter="url(#clay)"><circle cx="460" cy="760" r="44" fill="#c3cde0"/><circle cx="420" cy="740" r="30" fill="#aab5cb"/><circle cx="500" cy="740" r="30" fill="#aab5cb"/><circle cx="796" cy="760" r="44" fill="#9b6a43"/><circle cx="756" cy="748" r="18" fill="#9b6a43"/><circle cx="836" cy="748" r="18" fill="#9b6a43"/><ellipse cx="796" cy="772" rx="28" ry="22" fill="#f2d2b0"/></g>
  <g fill="#2b1d14"><circle cx="448" cy="752" r="6"/><circle cx="472" cy="752" r="6"/><circle cx="786" cy="764" r="6"/><circle cx="806" cy="764" r="6"/></g>
  <g id="doorL" filter="url(#claySm)"><rect x="396" y="1060" width="232" height="30" rx="15" fill="#3aa89c"/><rect x="396" y="1520" width="232" height="30" rx="15" fill="#3aa89c"/>${bars(396)}</g>
  <g id="doorR" filter="url(#claySm)"><rect x="628" y="1060" width="232" height="30" rx="15" fill="#3aa89c"/><rect x="628" y="1520" width="232" height="30" rx="15" fill="#3aa89c"/>${bars(628)}</g>`;
}
// ---------- الزرافة ----------
function giraffeB() {
  const legs = [700, 770, 905, 975].map(x => `<rect x="${x - 20}" y="1200" width="40" height="${GY - 1210}" rx="18" fill="#f6c453"/><ellipse cx="${x}" cy="${GY - 6}" rx="26" ry="14" fill="#6b4528"/>`).join('');
  const spots = [[780, 1160, 26], [850, 1210, 30], [920, 1150, 22], [960, 1220, 20], [740, 1220, 18], [870, 1120, 18]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#d9902f"/>`).join('');
  return `${tree(1010, 1480, 1.3, '#7fd09a', '#5cb47e')}<ellipse cx="840" cy="${GY + 4}" rx="230" ry="26" fill="url(#clShadow)"/>
  <g filter="url(#clay)">${legs}</g><g id="gTail"><path d="M1030 1170 Q 1070 1230 1060 1300" stroke="#d9902f" stroke-width="12" fill="none" stroke-linecap="round"/><ellipse cx="1060" cy="1305" rx="14" ry="22" fill="#6b4528"/></g>
  <g filter="url(#clay)"><ellipse cx="850" cy="1180" rx="195" ry="112" fill="#f6c453"/></g><g clip-path="none">${spots}</g><g id="gNeck" filter="url(#clay)"><path id="gN1" d="" stroke="#f6c453" stroke-width="80" fill="none" stroke-linecap="round"/></g><path id="gN2" d="" stroke="#d9902f" stroke-width="30" fill="none" stroke-linecap="round" stroke-dasharray="2 62" opacity=".95"/>`;
}
function giraffeF() {
  return `
  <g id="gHead"><g filter="url(#clay)"><ellipse cx="-70" cy="0" rx="86" ry="58" fill="#f6c453"/><ellipse cx="-145" cy="22" rx="54" ry="40" fill="#fbdc8e"/>
    <path d="M-40 -46 L-32 -110 M-6 -42 L6 -104" stroke="#d9902f" stroke-width="14" stroke-linecap="round"/><circle cx="-32" cy="-114" r="15" fill="#6b4528"/><circle cx="6" cy="-108" r="15" fill="#6b4528"/>
    <ellipse cx="6" cy="-26" rx="36" ry="15" transform="rotate(25 6 -26)" fill="#f6c453"/></g>
    <circle cx="-40" cy="20" r="14" fill="#d9902f"/><circle cx="-95" cy="-30" r="10" fill="#d9902f"/><ellipse cx="6" cy="-26" rx="20" ry="7" transform="rotate(25 6 -26)" fill="#ff9ec7"/>
    <circle cx="-168" cy="12" r="6" fill="#6b4528"/><circle cx="-148" cy="6" r="6" fill="#6b4528"/>
    <g id="gEye"><ellipse cx="-78" cy="-12" rx="21" ry="24" fill="#fff"/><circle cx="-84" cy="-8" r="13" fill="#2b1d14"/><circle cx="-88" cy="-13" r="5" fill="#fff"/></g>
    <path d="M-98 -34 l-8 -12 M-86 -37 l-4 -14 M-72 -36 l2 -14" stroke="#2b1d14" stroke-width="4" stroke-linecap="round"/>
    <ellipse cx="-118" cy="36" rx="16" ry="9" fill="#ff9ec7" opacity=".6"/>
    <path id="gTongue" d="M-182 42 q -34 10 -40 44 q 10 14 24 0 q 8 -22 18 -40 z" fill="#8e6be0"/>
    <path d="M-190 44 Q -160 60 -130 46" stroke="#6b4528" stroke-width="5" fill="none" stroke-linecap="round"/></g>`;
}
// ---------- الفيل ----------
function elephantB() {
  const legs = [725, 805, 935, 1010].map(x => `<rect x="${x - 36}" y="1360" width="72" height="${GY - 1365}" rx="30" fill="#b9c3d6"/>`).join('');
  return `${tree(1060, 1470, 1.2, '#6cc08a', '#5aa877')}<ellipse cx="830" cy="${GY + 4}" rx="280" ry="28" fill="url(#clShadow)"/>
  <g filter="url(#clay)">${legs}</g>${[725, 805, 935, 1010].map(x => `<g fill="#fffdf8"><circle cx="${x - 18}" cy="${GY - 10}" r="8"/><circle cx="${x}" cy="${GY - 8}" r="8"/><circle cx="${x + 18}" cy="${GY - 10}" r="8"/></g>`).join('')}
  <g id="eTail"><path d="M1095 1280 Q 1130 1330 1118 1380" stroke="#a6b1c6" stroke-width="12" fill="none" stroke-linecap="round"/></g>
  <g filter="url(#clay)"><ellipse cx="870" cy="1290" rx="235" ry="175" fill="#b9c3d6"/></g>
  <g id="eEar" filter="url(#clay)"><ellipse cx="735" cy="1225" rx="108" ry="142" fill="#a9b4ca"/><ellipse cx="728" cy="1228" rx="72" ry="100" fill="#f3b7c4"/></g>
  <g filter="url(#clay)"><circle cx="640" cy="1215" r="135" fill="#c3cde0"/></g>
  <g filter="url(#claySm)" transform="translate(600 1490) scale(.8) translate(-600 -1560)"><ellipse cx="600" cy="1560" rx="95" ry="34" fill="#ff8a7a"/><rect x="505" y="1500" width="190" height="62" rx="26" fill="#ff8a7a"/><ellipse cx="600" cy="1502" rx="86" ry="22" fill="url(#clWater)"/></g>
  <g id="eEye"><ellipse cx="588" cy="1172" rx="20" ry="24" fill="#fff"/><circle cx="582" cy="1178" r="13" fill="#2b1d14"/><circle cx="578" cy="1172" r="5" fill="#fff"/></g>
  <path d="M560 1138 q 22 -14 44 -2" stroke="#7d87a0" stroke-width="5" fill="none" stroke-linecap="round"/>
  <ellipse cx="625" cy="1250" rx="22" ry="12" fill="#ff9ec7" opacity=".6"/>
  <path d="M598 1300 q 26 18 52 4" stroke="#7d87a0" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M560 1306 q -20 16 -34 36 q 20 -6 40 -24" fill="#fffdf8" filter="url(#claySm)"/><g id="eRain"></g>
  <g id="frog"><g filter="url(#claySm)"><ellipse cx="0" cy="-22" rx="34" ry="24" fill="#6fd06a"/><circle cx="-16" cy="-44" r="13" fill="#6fd06a"/><circle cx="16" cy="-44" r="13" fill="#6fd06a"/><ellipse cx="-26" cy="-4" rx="14" ry="7" fill="#5cbf58"/><ellipse cx="26" cy="-4" rx="14" ry="7" fill="#5cbf58"/></g>
    <circle cx="-16" cy="-45" r="7" fill="#fff"/><circle cx="16" cy="-45" r="7" fill="#fff"/><circle cx="-15" cy="-44" r="4" fill="#2b1d14"/><circle cx="17" cy="-44" r="4" fill="#2b1d14"/>
    <path d="M-12 -20 Q 0 -12 12 -20" stroke="#2b6a2a" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse id="frogS" cx="0" cy="-12" rx="0" ry="0" fill="#ffd0e0" opacity=".85"/></g><g filter="url(#clay)"><path id="eT1" d="" stroke="#c3cde0" stroke-width="64" fill="none" stroke-linecap="round"/></g><path id="eT2" d="" stroke="#a5b0c6" stroke-width="58" fill="none" stroke-dasharray="3 30" opacity=".55"/>
  <ellipse id="eTip" rx="22" ry="14" fill="#8e98b0"/>`;
}
function elephantF() {
  return `<g id="eSpray"></g>`;
}
// ---------- القرد ----------
function banana(x, y, rot, s, half, peel) {
  const body = half ? 'M-42 -4 Q 0 46 42 -4 Q 4 8 -42 -4 Z' : 'M-72 -10 Q 0 66 72 -10 Q 4 12 -72 -10 Z';
  return `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${s})"><path d="${body}" fill="#ffd94a" stroke="#c99a1a" stroke-width="5" stroke-linejoin="round"/>${half ? '' : '<path d="M70 -6 l10 -8" stroke="#6b4528" stroke-width="8" stroke-linecap="round"/>'}
  ${peel ? '<path d="M30 0 q 18 22 6 40 M30 0 q 30 6 40 26 M30 0 q -2 28 -20 36" stroke="#ffd94a" stroke-width="12" fill="none" stroke-linecap="round"/>' : ''}</g>`;
}
function monkeyBody(id) {   // قرد واقف، مبدؤه عند الورك (0,0)
  return `<g id="${id}">
    <path id="${id}Tail" d="" stroke="#8a5a36" stroke-width="16" fill="none" stroke-linecap="round"/>
    <path d="M-22 -6 L-34 32 M22 -6 L34 32" stroke="#8a5a36" stroke-width="22" stroke-linecap="round"/>
    <g filter="url(#clay)"><ellipse cx="0" cy="-55" rx="48" ry="62" fill="#9b6a43"/></g><ellipse cx="0" cy="-48" rx="30" ry="42" fill="#f2d2b0"/>
    <path id="${id}AL" d="" stroke="#9b6a43" stroke-width="20" fill="none" stroke-linecap="round"/><path id="${id}AR" d="" stroke="#9b6a43" stroke-width="20" fill="none" stroke-linecap="round"/>
    <g id="${id}Ban"></g>
    <g id="${id}Head"><g filter="url(#clay)"><circle cx="-56" cy="-152" r="22" fill="#9b6a43"/><circle cx="56" cy="-152" r="22" fill="#9b6a43"/><circle cx="0" cy="-150" r="58" fill="#9b6a43"/></g>
      <circle cx="-56" cy="-152" r="12" fill="#f2d2b0"/><circle cx="56" cy="-152" r="12" fill="#f2d2b0"/>
      <path d="M-40 -150 a 22 24 0 0 1 40 -6 a 22 24 0 0 1 40 6 q 6 40 -40 50 q -46 -10 -40 -50 z" fill="#f2d2b0"/>
      <g id="${id}Eye"><circle cx="-18" cy="-152" r="10" fill="#2b1d14"/><circle cx="18" cy="-152" r="10" fill="#2b1d14"/><circle cx="-15" cy="-155" r="3.5" fill="#fff"/><circle cx="21" cy="-155" r="3.5" fill="#fff"/></g>
      <path id="${id}Mo" d="M-16 -122 Q 0 -110 16 -122" stroke="#5a3418" stroke-width="5" fill="none" stroke-linecap="round"/></g></g>`;
}
function monkeyB() {
  return `<g filter="url(#claySm)"><rect x="930" y="740" width="70" height="${GY - 740}" rx="30" fill="#b07a4c"/></g><ellipse cx="965" cy="${GY + 2}" rx="110" ry="20" fill="url(#clShadow)"/>
  <g filter="url(#clay)"><circle cx="980" cy="620" r="160" fill="#5cb47e"/><circle cx="840" cy="680" r="110" fill="#6cc08a"/><circle cx="1080" cy="720" r="120" fill="#4e9f6c"/></g>`;
}
function monkeyF() {
  return `<g filter="url(#claySm)"><path d="M960 760 Q 600 790 80 800" stroke="#b07a4c" stroke-width="40" fill="none" stroke-linecap="round"/></g>
  <g filter="url(#clay)">${[[160, 770, 44], [380, 772, 52], [560, 760, 40], [720, 752, 48]].map(([x, y, r], i) => `<circle cx="${x}" cy="${y - 34}" r="${r}" fill="${['#6cc08a', '#5cb47e', '#7fd09a', '#5aa877'][i]}"/>`).join('')}</g>
  ${monkeyBody('mk')}<g id="mkFx"></g>`;
}
// ---------- البطاريق ----------
function penguin(i) {
  return `<g id="p${i}"><g filter="url(#clay)"><ellipse cx="-22" cy="0" rx="24" ry="10" fill="#ff9a3c"/><ellipse cx="22" cy="0" rx="24" ry="10" fill="#ff9a3c"/>
    <ellipse id="p${i}fl" cx="-56" cy="-90" rx="15" ry="44" fill="#2f3b5c"/><ellipse id="p${i}fr" cx="56" cy="-90" rx="15" ry="44" fill="#2f3b5c"/>
    <ellipse cx="0" cy="-88" rx="60" ry="88" fill="#2f3b5c"/></g><ellipse cx="0" cy="-74" rx="42" ry="64" fill="#fff8ee"/>
    <circle cx="-16" cy="-132" r="12" fill="#fff"/><circle cx="16" cy="-132" r="12" fill="#fff"/><circle cx="-14" cy="-130" r="6.5" fill="#2b1d14"/><circle cx="18" cy="-130" r="6.5" fill="#2b1d14"/>
    <path d="M-12 -114 L12 -114 L0 -98 Z" fill="#ff9a3c"/><ellipse cx="-30" cy="-108" rx="9" ry="5" fill="#ff9ec7" opacity=".7"/><ellipse cx="30" cy="-108" rx="9" ry="5" fill="#ff9ec7" opacity=".7"/></g>`;
}
function penguinB() {
  return `<g filter="url(#clay)"><ellipse cx="1040" cy="1482" rx="170" ry="44" fill="#e9f6ff"/></g><ellipse cx="1040" cy="1478" rx="140" ry="30" fill="url(#clWater)"/>
  <g filter="url(#clay)"><rect x="880" y="1330" width="110" height="90" rx="22" fill="#eef8ff"/><rect x="960" y="1260" width="120" height="160" rx="26" fill="#e2f2ff"/><rect x="820" y="1380" width="90" height="70" rx="20" fill="#f4fbff"/></g>
  <g id="pSplash"></g>${[0, 1, 2].map(penguin).join('')}`;
}
// ---------- الأسد ----------
function lionB() {
  return `${tree(1050, 1450, 1.25, '#7fd09a', '#6cbf88')}<ellipse cx="830" cy="${GY + 2}" rx="250" ry="26" fill="url(#clShadow)"/>
  <g filter="url(#clay)"><path d="M590 ${GY} Q 600 1380 760 1360 Q 960 1330 1070 1400 Q 1110 1500 1080 ${GY} Z" fill="#c9b8a6"/><ellipse cx="700" cy="1520" rx="80" ry="60" fill="#d6c6b4"/></g>
  <g id="lion" transform="translate(820 1372)">
    <g id="lTail"><path d="M150 -30 Q 230 -10 240 60" stroke="#f2b04f" stroke-width="14" fill="none" stroke-linecap="round"/><ellipse cx="240" cy="70" rx="16" ry="22" fill="#e0823a"/></g>
    <g id="lBody" filter="url(#clay)"><ellipse cx="50" cy="-58" rx="170" ry="72" fill="#f2b04f"/><ellipse cx="150" cy="-20" rx="50" ry="34" fill="#f2b04f"/></g>
    <g filter="url(#clay)"><ellipse cx="-110" cy="-6" rx="46" ry="24" fill="#f7c66a"/><ellipse cx="-20" cy="-2" rx="46" ry="24" fill="#f7c66a"/></g>
    <g id="lHead" transform="translate(-120 -118)">
      <g id="lMane" filter="url(#clay)"><circle r="96" fill="#e0823a"/>${[...Array(14)].map((_, i) => `<circle cx="${f1(Math.cos(i * Math.PI / 7) * 92)}" cy="${f1(Math.sin(i * Math.PI / 7) * 92)}" r="32" fill="#e0823a"/>`).join('')}</g>
      <g filter="url(#clay)"><circle cx="-52" cy="-56" r="22" fill="#f7c66a"/><circle cx="52" cy="-56" r="22" fill="#f7c66a"/><circle r="70" fill="#f7c66a"/></g>
      <circle cx="-52" cy="-56" r="11" fill="#e8956a"/><circle cx="52" cy="-56" r="11" fill="#e8956a"/>
      <g id="lEyeC"><path d="M-36 -14 q 12 10 24 0 M12 -14 q 12 10 24 0" stroke="#5a3418" stroke-width="5" fill="none" stroke-linecap="round"/></g>
      <g id="lEyeO" opacity="0"><circle cx="-24" cy="-16" r="13" fill="#fff"/><circle cx="24" cy="-16" r="13" fill="#fff"/><circle cx="-22" cy="-14" r="8" fill="#2b1d14"/><circle cx="26" cy="-14" r="8" fill="#2b1d14"/><circle cx="-20" cy="-17" r="3" fill="#fff"/><circle cx="28" cy="-17" r="3" fill="#fff"/></g>
      <circle cx="-14" cy="22" r="18" fill="#fff1d6"/><circle cx="14" cy="22" r="18" fill="#fff1d6"/>
      <g id="lMouthO" transform="translate(0 34)"><ellipse rx="34" ry="40" fill="#7a2430"/><ellipse cx="0" cy="22" rx="20" ry="12" fill="#ff8596"/><path d="M-20 -30 l6 14 l6 -14 M8 -30 l6 14 l6 -14" fill="#fff"/></g>
      <path id="lMouthC" d="M-16 36 Q 0 46 16 36" stroke="#5a3418" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path d="M-10 6 L10 6 L0 18 Z" fill="#8a4b2a"/>
      <circle id="lBub" cx="12" cy="20" r="0" fill="#bfe8ff" opacity=".75" stroke="#fff" stroke-width="3"/>
      <ellipse cx="-44" cy="20" rx="12" ry="7" fill="#ff9ec7" opacity=".55"/><ellipse cx="44" cy="20" rx="12" ry="7" fill="#ff9ec7" opacity=".55"/></g>
  </g>`;
}
// ---------- أداء الطفلين بإطارات مفتاحية ----------
const N0 = { x: 0, j: 0, lean: 0, sq: 0, aL: 8, aR: -8, tilt: 0, lx: 0, ly: 0, mo: .15, mf: 0, mO: 0, eye: 1, lg: 0, wd: 0, clap: 0, shk: 0, tip: 0, chew: 0, rL: 1, rR: 1 };
function keys(list) { const out = []; let cur = { ...N0 }; for (const [t, o] of list) { cur = o === 'N' ? { ...N0 } : { ...cur, ...o }; out.push([t, { ...cur }]); } return out; }
const SK = keys([[0, {}], [.22, { sq: .12, mo: .3 }], [.42, { sq: 0, j: 70, aL: 150, aR: -150, mo: .8 }], [.72, { j: 0, sq: .08 }], [.95, { sq: 0, aL: 40, aR: -40, mo: .6 }], [2.2, { aL: 8, aR: -8, mo: .3 }],
  [5.0, 'N'], [5.5, { ly: -1, mO: 1, mo: .5, tilt: -3 }], [6.6, { lean: -4, mo: .7 }], [7.4, { mo: .4 }], [7.65, { eye: .1, sq: .06, mO: 0, mo: .2, lean: 0 }], [8.5, {}],
  [8.8, { eye: 1, mO: 1, mo: .6, aL: 158, tilt: 4 }], [9.6, { mO: 0, mo: .5, ly: 0 }], [10.0, { eye: .35, mo: .85, lg: 1, aL: 60, tilt: 0 }], [10.8, { eye: 1, mo: .3, lg: 0, aL: 8 }],
  [13.4, { lx: 1, mo: .25 }], [14.6, { ly: -.4, mo: .4 }], [15.3, { mO: 1, mo: .5 }], [15.75, { eye: .1, mo: .7, sq: .05, aL: 60, aR: -60, lean: -6 }], [16.6, { mo: .5 }], [16.7, { shk: 1 }], [17.3, { shk: 0, eye: 1, lean: 0, sq: 0, aL: 8, aR: -8 }],
  [17.6, { ly: -1, lx: 0, mO: 1, mo: .8, aL: 150, aR: -150 }], [19.2, { mO: 0, mo: .75, aL: 140, aR: -140, eye: .35, lg: .6 }], [20.0, 'N'],
  [22.4, { lx: 1, mo: .3 }], [22.8, { aR: -70, mo: .5 }], [23.15, {}], [23.45, { aR: -20, lx: 0, mo: .3 }], [23.95, { aR: 145, rR: .8, mo: 1 }], [24.25, {}], [24.4, { aR: 138, mo: .05, sq: .05 }],
  [24.65, { aR: 115, rR: .9, lx: .7, ly: .7, mo: .1, tilt: 6, sq: 0 }], [25.2, { ly: -1, lx: -.3, aR: 50, rR: 1, tilt: -2, mo: .35, mO: 1 }], [25.55, { mf: 1, mO: 0, mo: .2, ly: .3, lx: 0, tilt: 7, aR: -8 }], [26.2, { lx: 1 }],
  [26.55, { aR: -70, mf: 0, mo: .5, tilt: 0 }], [27.0, { aR: -20, mo: .6, eye: .35 }], [27.3, { aR: 145, rR: .8, mo: .7, eye: 1, lx: 0 }], [27.55, { aR: 140, mo: .1, chew: 1 }], [28.1, { aR: 8, rR: 1, chew: 0, mo: .3 }],
  [30.2, { lx: 1 }], [30.45, { wd: 1, aL: 22, aR: -22, mo: .5, lx: 0 }], [33.0, { wd: 0, aL: 8, aR: -8, lx: 1, mO: 1, mo: .6 }], [33.55, { clap: 1, mO: 0, mo: .8, eye: .35, lg: .5 }], [34.5, 'N'],
  [34.7, { tip: 1, mo: .1 }], [36.0, { tip: 0, lean: 6, lx: 1, mo: .1 }], [36.8, { mO: 1, mo: .3 }], [37.25, {}], [37.45, { x: 36, j: 55, aL: 150, aR: 100, rR: .85, eye: 1, mo: .9, lean: 8 }], [37.75, { j: 0 }],
  [38.1, { mO: 0, mo: .5 }], [38.45, { x: 0, lean: 0, aL: 8, aR: -8, rR: 1, lg: .8, eye: .35, mo: .8 }], [38.9, 'N'], [40, 'N']]);
const MK = keys([[0, {}], [.22, { sq: .12, mo: .3 }], [.45, { sq: 0, j: 82, aL: 150, aR: -150, mo: .8 }], [.75, { j: 0, sq: .08 }], [.98, { sq: 0, aL: 40, aR: -40, mo: .6 }], [2.2, { aL: 8, aR: -8, mo: .3 }],
  [5.0, 'N'], [5.35, { aR: -160, ly: -1, mo: .6 }], [6.4, { aR: -10, mO: 1, mo: .5, lx: -.5 }], [7.6, { lx: -1, ly: 0, mO: 0, mo: .3 }], [8.35, { aR: 149, rR: .8, eye: .35, mo: .7, lg: 1 }], [10.3, { aR: 60, rR: 1, lg: .6 }], [10.9, 'N'],
  [13.4, { lx: 1 }], [14.6, { ly: -.5, mO: 1, mo: .4 }], [15.2, { mo: .6 }], [15.42, { sq: .32, aL: 160, aR: -160, rL: .72, rR: .72, eye: .1, mO: 0, mo: .2 }], [16.6, {}], [17.0, { sq: 0, aL: 8, aR: -8, rL: 1, rR: 1, eye: 1, lx: -1, ly: 0, mo: .5 }],
  [17.6, { ly: -1, lx: 0, mO: 1, mo: .8, aL: 150, aR: -150 }], [19.2, { eye: .35, lg: .5, mO: 0, mo: .7, aL: 140, aR: -140 }], [20.0, 'N'],
  [22.4, {}], [22.55, { aL: 30, aR: -30, mo: .5, lx: -1 }], [22.85, { aL: 70 }], [23.15, {}], [23.45, { aL: 8, lx: 0 }], [23.9, { lx: -1, ly: -.5, mO: 1, mo: .5 }], [24.3, { mo: .8, aL: 60, aR: -60 }],
  [24.8, { ly: -1, lx: -.6, mo: .5, aL: 8, aR: -8 }], [25.5, { lx: -1, ly: 0, mO: 0, mf: .6, mo: .2 }], [25.85, { aL: -40, aR: 40, lx: 0, ly: .6, mo: .3, mf: 0 }], [26.15, {}],
  [26.45, { aL: 70, aR: -10, lx: -1, ly: 0, mo: .5 }], [26.75, {}], [27.05, { aL: 8, eye: .35, mo: .7 }], [27.4, { aR: 149, rR: .8, eye: 1, mo: .6, lx: 0 }], [27.65, { aR: 140, mo: .1, chew: 1 }], [28.1, { aR: -8, rR: 1, chew: 0, mo: .3 }],
  [30.2, { lx: 1 }], [30.45, { wd: 1, aL: 22, aR: -22, mo: .5, lx: 0 }], [33.0, { wd: 0, aL: 8, aR: -8, mO: 1, mo: .7, lx: 1 }], [33.55, { clap: 1, lg: .5, eye: .35, mo: .8, mO: 0 }], [34.5, 'N'],
  [34.8, { tip: 1, aR: 149, rR: .8, mo: .1 }], [36.0, { tip: 0, lean: 6, lx: 1 }], [36.8, { mO: 1, mo: .3 }], [37.25, {}], [37.45, { x: -36, j: 62, aL: -100, aR: -150, rL: .85, rR: 1, eye: 1, mo: .9, lean: -8 }], [37.75, { j: 0 }],
  [38.1, { mO: 0, mo: .5 }], [38.45, { x: 0, lean: 0, aL: 8, aR: -8, rL: 1, lg: .8, eye: .35, mo: .8 }], [38.9, 'N'], [40, 'N']]);
const SNAP = new Set(['mO', 'wd', 'clap', 'tip', 'chew', 'shk']);
function poseAt(KS, t) {
  let i = 0; while (i < KS.length - 2 && KS[i + 1][0] <= t) i++;
  const [a, A] = KS[i], [b, B] = KS[i + 1], k = sm(seg(t, a, b)), o = {};
  for (const f in A) o[f] = SNAP.has(f) ? (k < .5 ? A[f] : B[f]) : lerp(A[f], B[f], k);
  // المخالفة: الحركات السريعة تتجاوز قليلاً ثم تستقر (تأخّر الأطراف)
  const fast = b - a < .45 && t > a && t < b + .25; if (fast) { const ov = Math.sin(seg(t, b, b + .25) * Math.PI) * .08; o.aL += (B.aL - A.aL) * ov; o.aR += (B.aR - A.aR) * ov; }
  return o;
}
const CX = { S: 370, M: 720 }, NECK = { S: [370, 1150], M: [720, 1150] }, SHO = { S: { L: [282, 1205], R: [462, 1205] }, M: { L: [642, 1212], R: [798, 1212] } };
function mouth(who, P) {
  const [x0, x1, y] = who === 'S' ? [318, 424, 995] : [676, 764, 1002], cx = (x0 + x1) / 2, w = (x1 - x0) / 2, open = clamp(P.mo);
  let d, tg = '';
  if (P.mO) { const rx = w * (.32 + open * .12), ry = 14 + open * 26, cy = y + 16; d = `M${cx - rx} ${cy} a ${rx} ${ry} 0 1 0 ${2 * rx} 0 a ${rx} ${ry} 0 1 0 ${-2 * rx} 0 Z`; }
  else if (P.mf > .5) { d = `M${x0 + 14} ${y + 26} Q ${cx} ${y - 6} ${x1 - 14} ${y + 26} Q ${cx} ${y + 6} ${x0 + 14} ${y + 26} Z`; }
  else { const lo = y + 28 + open * 50; d = `M${x0} ${y} Q ${cx} ${lo + 10} ${x1} ${y} Q ${cx} ${y + 14 - open * 6} ${x0} ${y} Z`;
    tg = open > .2 ? `M${cx - w * .5} ${lo - 8} Q ${cx} ${lo - 22 - open * 8} ${cx + w * .5} ${lo - 8} Q ${cx} ${lo + 2} ${cx - w * .5} ${lo - 8} Z` : ''; }
  $(who + 'M').setAttribute('d', d); $(who + 'T').setAttribute('d', tg);
}
function kid(who, t) {
  const P = poseAt(who === 'S' ? SK : MK, t), cx = CX[who], off = who === 'S' ? 0 : .37;
  let x = P.x, j = P.j, lean = P.lean, aL = P.aL, aR = P.aR, tilt = P.tilt, sq = P.sq, mo = P.mo;
  // تنفّس وتمايل خامل دائم
  sq += Math.sin(t * 2.6 + off * 5) * .008; tilt += Math.sin(t * 1.3 + off * 4) * 1.6;
  const w = walking(t);
  if (w) { const ph = (t - w[0]) * (P.tip ? 2.6 : 4.4) * Math.PI + off * Math.PI, st = Math.abs(Math.sin(ph)), ramp = sm(seg(t, w[0], w[0] + .25)) * sm(seg(t, w[1], w[1] - .25));
    j += st * (P.tip ? 30 : 16) * ramp; lean += Math.sin(ph) * 3 * ramp + (P.tip ? 4 : 2) * ramp;
    if (!P.tip) { aL += Math.sin(ph) * 22 * ramp; aR += Math.sin(ph) * 22 * ramp; } else { aL += 30 * ramp; }
    mo = Math.max(mo, .25); }
  if (P.wd) { const b = (t - 30.45) / BEAT, ph = b * Math.PI; lean += Math.sin(ph) * 11; j += Math.abs(Math.sin(ph)) * 10; aL += Math.abs(Math.sin(ph)) * 18; aR -= Math.abs(Math.sin(ph)) * 18; }
  if (P.clap) { const c = Math.abs(Math.sin((t - 33.55) / BEAT * Math.PI)); aL = lerp(60, -38, c); aR = lerp(-60, 38, c); }
  if (P.lg) { j += Math.abs(Math.sin(t * 16)) * 8 * P.lg; tilt += Math.sin(t * 16) * 3 * P.lg; }
  if (P.shk) { const k = seg(t, 16.7, 17.3); lean += Math.sin(k * Math.PI * 10) * 9 * (1 - k); tilt += Math.sin(k * Math.PI * 10 + 1) * 10 * (1 - k); }
  if (P.chew) mo = .08 + Math.abs(Math.sin(t * 12)) * .25;
  const X = (who === 'S' ? SX : MX) + x, RG = RIG[who], s = 1 / K;
  // ---- الهيكل: جذع يحمله الورك فوق قدمين ثابتتين، وركبتان وكوعان بحركية عكسية ----
  let drop = Math.min(clamp(sq, 0, 1) * 650, 125), sy = 1 - Math.max(0, sq - .2) * .6, bx = 0, liftL = 0, liftR = 0, fxL = 0, fxR = 0, rotL = 0, rotR = 0, rL = P.rL, rR = P.rR;
  if (w) { const ph = (t - w[0]) * (P.tip ? 2.6 : 4.4) * Math.PI + off * Math.PI, ramp = sm(seg(t, w[0], w[0] + .25)) * sm(seg(t, w[1], w[1] - .25)), H = P.tip ? 70 : 46, sn = Math.sin(ph);
    liftL = Math.max(0, sn) * H * ramp; liftR = Math.max(0, -sn) * H * ramp; rotL = Math.max(0, sn) * -14 * ramp; rotR = Math.max(0, -sn) * 14 * ramp;
    drop += (1 - Math.abs(sn)) * 16 * ramp; bx += sn * 9 * ramp; j -= Math.abs(sn) * (P.tip ? 30 : 16) * ramp;
    const lag = Math.sin(ph - .5); rL = rL - (1 - Math.abs(lag)) * .04 * ramp; rR = rR - Math.abs(lag) * .05 * ramp; }
  if (P.wd) { const ph = (t - 30.45) / BEAT * Math.PI, sn = Math.sin(ph); liftL = Math.max(0, -sn) * 30; liftR = Math.max(0, sn) * 30; drop += (1 - Math.abs(sn)) * 14; j -= Math.abs(sn) * 10; }
  if (P.lg) { j -= Math.abs(Math.sin(t * 16)) * 8 * P.lg; drop += Math.abs(Math.sin(t * 16)) * 14 * P.lg; }
  if (j > 6) { const tk = clamp(j / 50) * 34; liftL += tk; liftR += tk; rotL -= tk * .3; rotR += tk * .3; }
  const jj = Math.max(0, j);
  $('w' + who).setAttribute('transform', `translate(${f1(X)} ${f1(GY - jj)}) scale(${K}) translate(${-cx} -1712)`);
  $('sh' + who).setAttribute('cx', f1(X)); $('sh' + who).setAttribute('rx', f1((who === 'S' ? 78 : 80) * (1 - Math.min(.5, jj / 220))));
  // الجذع: يهبط ويميل حول الورك
  const PV = [cx, RG.hipY], bodyT = p => { const dx = p[0] - PV[0], dy = (p[1] - PV[1]) * sy, c = Math.cos(lean * Math.PI / 180), sn2 = Math.sin(lean * Math.PI / 180); return [PV[0] + dx * c - dy * sn2 + bx, PV[1] + dx * sn2 + dy * c + drop]; };
  $(who + 'body').setAttribute('transform', `translate(${f1(bx)} ${f1(drop)}) rotate(${f1(lean)} ${PV[0]} ${PV[1]}) translate(${PV[0]} ${PV[1]}) scale(1 ${sy.toFixed(3)}) translate(${-PV[0]} ${-PV[1]})`);
  // الساقان
  for (const [L, lift, fx, rot, side] of [['L', liftL, fxL, rotL, -1], ['R', liftR, fxR, rotR, 1]]) {
    const hip = bodyT(RG['hip' + L]), an = [RG['ank' + L][0] + fx, RG['ank' + L][1] - lift], kn = ik(hip, an, RG.thigh, RG.shin, side, cx, .55);
    const d = `M${f1(hip[0])} ${f1(hip[1])} L${f1(kn[0])} ${f1(kn[1])} L${f1(an[0])} ${f1(an[1])}`;
    $(who + 'lg' + L + '0').setAttribute('d', d); $(who + 'lg' + L + '1').setAttribute('d', d);
    if (RG.cuff) { const ux = an[0] - kn[0], uy = an[1] - kn[1], ul = Math.hypot(ux, uy) || 1, c = [an[0] - ux / ul * 18, an[1] - uy / ul * 18], px = -uy / ul * 34, py = ux / ul * 34;
      $(who + 'cf' + L).setAttribute('d', `M${f1(c[0] - px)} ${f1(c[1] - py)} L${f1(c[0] + px)} ${f1(c[1] + py)}`); }
    $(who + 'ft' + L).setAttribute('transform', `translate(${f1(an[0] - RG['ank' + L][0])} ${f1(an[1] - RG['ank' + L][1])}) rotate(${f1(rot)} ${RG['ank' + L][0]} ${RG['ank' + L][1]})`); }
  // الذراعان: اتجاه الكتف←اليد + مدى المدّ، والكوع ينثني للخارج
  for (const [L, ang, reach, side] of [['L', aL, rL, -1], ['R', aR, rR, 1]]) {
    const A = RG.arm[L], sh = A.sh, c = Math.cos(ang * Math.PI / 180), sn2 = Math.sin(ang * Math.PI / 180), v = [A.hand[0] - sh[0], A.hand[1] - sh[1]];
    const hand = [sh[0] + (v[0] * c - v[1] * sn2) * reach, sh[1] + (v[0] * sn2 + v[1] * c) * reach], el = ik(sh, hand, A.up, A.fore, side, cx, 1);
    const fl = Math.hypot(hand[0] - el[0], hand[1] - el[1]) || 1, wr = [hand[0] - (hand[0] - el[0]) / fl * 15, hand[1] - (hand[1] - el[1]) / fl * 15];
    const d = `M${sh[0]} ${sh[1]} L${f1(el[0])} ${f1(el[1])} L${f1(wr[0])} ${f1(wr[1])}`;
    A.p0.setAttribute('d', d); A.p1.setAttribute('d', d); A.hd.setAttribute('cx', f1(hand[0])); A.hd.setAttribute('cy', f1(hand[1]));
    const fa = Math.atan2(hand[1] - el[1], hand[0] - el[0]) * 180 / Math.PI - A.fa0;
    if (A.prop) A.prop.setAttribute('transform', `translate(${f1(hand[0])} ${f1(hand[1])}) rotate(${f1(fa)}) translate(${-A.hand[0]} ${-A.hand[1]})`); }
  $(who + 'H').setAttribute('transform', `rotate(${f1(tilt)} ${NECK[who][0]} ${NECK[who][1]})`);
  const bl = ((t + 1.6 + off * 3) % 3.3) < .12 ? .1 : 1, ey = who === 'S' ? 905 : 918, e = Math.min(P.eye, bl);
  $(who + 'E').setAttribute('transform', `translate(0 ${ey}) scale(1 ${e.toFixed(2)}) translate(0 ${-ey})`);
  $(who + 'P').setAttribute('transform', `translate(${f1(P.lx * 13)} ${f1(P.ly * 14)})`);
  mouth(who, { ...P, mo });
}
// حركية عكسية بعظمتين: المفصل الأوسط (ركبة/كوع) على الجهة البعيدة عن مركز الجسم، و«عمق» يقصّر الانثناء الأمامي
function ik(a, b, u, f, side, cx, depth) {
  const dx = b[0] - a[0], dy = b[1] - a[1], D = Math.hypot(dx, dy) || 1, d = Math.min(D, u + f - .01), m = (u * u - f * f + d * d) / (2 * d), h = Math.sqrt(Math.max(0, u * u - m * m));
  const ux = dx / D, uy = dy / D, P = [a[0] + ux * m, a[1] + uy * m], k1 = [P[0] - uy * h, P[1] + ux * h], k2 = [P[0] + uy * h, P[1] - ux * h];
  const k = (k1[0] - cx) * side > (k2[0] - cx) * side ? k1 : k2; return [P[0] + (k[0] - P[0]) * depth, P[1] + (k[1] - P[1]) * depth];
}
const RIG = {
  S: { hipY: 1462, hipL: [316, 1462], hipR: [424, 1462], ankL: [316, 1655], ankR: [424, 1655], thigh: 99, shin: 99, cuff: true,
    arm: { L: { sh: [282, 1205], hand: [258, 1400], up: 100, fore: 100 }, R: { sh: [462, 1205], hand: [488, 1400], up: 100, fore: 100 } } },
  M: { hipY: 1452, hipL: [680, 1452], hipR: [760, 1452], ankL: [677, 1668], ankR: [764, 1668], thigh: 110, shin: 110, cuff: false,
    arm: { L: { sh: [642, 1212], hand: [614, 1385], up: 90, fore: 90 }, R: { sh: [798, 1212], hand: [826, 1385], up: 90, fore: 90 } } } };
function rigKid(who) {
  const NS = 'http://www.w3.org/2000/svg', g = $(who), kids = [...g.children], aL = $(who + 'aL'), cut = kids.indexOf(aL), pre = kids.slice(0, cut), RG = RIG[who];
  const mk = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };
  const legs = document.createElementNS(NS, 'g'); legs.id = who + 'legs'; const body = document.createElementNS(NS, 'g'); body.id = who + 'body';
  const shoes = who === 'S' ? [pre[0], pre[1]] : [pre[2], pre[3]];
  pre.forEach(e => e.remove()); kids.slice(cut).forEach(e => body.appendChild(e)); g.appendChild(legs); g.appendChild(body);
  if (who === 'S') { const pv = mk('path', { d: 'M285 1380 H455 L458 1492 Q 370 1512 282 1492 Z', fill: 'url(#cord)' }, body); body.insertBefore(pv, body.firstChild); }
  for (const [L, i] of [['L', 0], ['R', 1]]) {
    if (who === 'S') { mk('path', { id: 'Slg' + L + '0', fill: 'none', stroke: '#3a2416', 'stroke-width': 80 }, legs); mk('path', { id: 'Slg' + L + '1', fill: 'none', stroke: 'url(#cord)', 'stroke-width': 66 }, legs); mk('path', { id: 'Scf' + L, stroke: '#4a2e18', 'stroke-width': 6 }, legs); }
    else { mk('path', { id: 'Mlg' + L + '0', fill: 'none', stroke: '#3a2416', 'stroke-width': 54 }, legs); mk('path', { id: 'Mlg' + L + '1', fill: 'none', stroke: '#4a4a52', 'stroke-width': 40 }, legs); }
    const ft = mk('g', { id: who + 'ft' + L }, legs); ft.appendChild(shoes[i]);
    mk('path', { d: who === 'S' ? ['M268 1702 H340', 'M408 1702 H480'][i] : ['M634 1700 H700', 'M748 1700 H812'][i], stroke: who === 'S' ? '#8a6a50' : '#ff8fb0', 'stroke-width': 6 }, ft); }
  body.appendChild($(who + 'aL')); body.appendChild($(who + 'aR'));   // الذراعان فوق الرأس لتصل اليد إلى الفم والشعر
  for (const L of ['L', 'R']) { const A = RG.arm[L], grp = $(who + 'a' + L), ch = [...grp.children]; A.p0 = ch[0]; A.p1 = ch[1]; A.hd = ch[2]; A.p0.setAttribute('stroke-linejoin', 'round'); A.p1.setAttribute('stroke-linejoin', 'round');
    const el = ik(A.sh, A.hand, A.up, A.fore, L === 'L' ? -1 : 1, who === 'S' ? 370 : 720, 1); A.fa0 = Math.atan2(A.hand[1] - el[1], A.hand[0] - el[0]) * 180 / Math.PI; }
}
// إكسسوارات الطفلين: موز في الأيدي، وشعر سند المنفوش بعد لحسة الزرافة، وقطرات الماء
function props(t) {
  const sHair = t > 8.25 && t < 38.95, kH = eob(seg(t, 8.25, 8.55));
  $('sHair').setAttribute('opacity', sHair ? 1 : 0); $('sHair').setAttribute('transform', `translate(370 760) scale(1 ${kH.toFixed(3)}) translate(-370 -760)`);
  const eatS = seg(t, 27.6, 28.1), eatM = seg(t, 27.7, 28.15);
  $('banS').innerHTML = t > 23.1 && t < 24.22 ? banana(488, 1408, 15, 1.15, false) : (t > 26.6 && t < 28.1 ? banana(488, 1408, 15, 1.15 * (1 - eatS * .85), true) : '');
  $('banML').innerHTML = t > 22.5 && t < 23.12 ? banana(614, 1392, -15, 1.15 * eob(seg(t, 22.5, 22.7)), false) : (t > 25.98 && t < 26.6 ? banana(614, 1392, -15, 1.15, true) : '');
  $('banMR').innerHTML = t > 22.5 && t < 25.98 ? banana(826, 1392, 15, 1.15 * eob(seg(t, 22.5, 22.7)), false) : (t > 25.98 && t < 28.15 ? banana(826, 1392, 15, 1.15 * (1 - eatM * .85), true) : '');
  const wet = seg(t, 15.8, 16.0) * (1 - seg(t, 19.5, 20.5));
  $('sWet').setAttribute('opacity', wet.toFixed(2));
  if (wet > 0) { const r = rnd(5); let s = ''; for (let i = 0; i < 9; i++) { const x0 = 250 + r() * 260, y0 = 760 + r() * 420, ph = ((t * .9 + r()) % 1); s += `<path transform="translate(${f1(x0)} ${f1(y0 + ph * 160)})" d="M0 -16 Q 10 0 0 10 Q -10 0 0 -16 Z" fill="#7fd6f0" stroke="#fff" stroke-width="3" opacity="${(1 - ph).toFixed(2)}"/>`; } $('sWet').innerHTML = s; }
}
// ---------- حركة التوقيع «العجنة»: دفقة كرات صلصال حول لحظة الذروة ----------
const POPS = [[.2, 628, 1080, 1.2], [8.28, 262, 1160, .7], [17.35, 340, 1130, 1], [24.22, 236, 1300, .7], [33.45, 1000, 1470, .9], [37.3, 700, 1240, 1.1]];
function pops(t) { let s = '';
  for (const [t0, x, y, sc] of POPS) { const l = t - t0; if (l < 0 || l > 1) continue; const r = rnd(t0 * 100 | 0);
    s += `<ellipse cx="${x}" cy="${y}" rx="${f1(eob(l * 2) * 150 * sc)}" ry="${f1(eob(l * 2) * 110 * sc)}" fill="none" stroke="#fffdf8" stroke-width="${f1(14 * (1 - l))}" opacity="${(1 - l).toFixed(2)}"/>`;
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + r(), d = eob(l * 1.6) * (140 + r() * 90) * sc, rr = (16 + r() * 10) * (1 - l) * sc;
      s += `<circle cx="${f1(x + Math.cos(a) * d)}" cy="${f1(y + Math.sin(a) * d + l * l * 120)}" r="${f1(rr)}" fill="${PAL[i % 6]}" filter="url(#claySm)"/>`; } }
  return s; }
// ---------- تحديث المحطات ----------
function giraffe(t) {
  const k = eob(seg(t, 6.0, 7.4)) * (1 - sm(seg(t, 8.6, 9.8))), sway = Math.sin(t * 1.3) * 10;
  const lick = t > 7.65 && t < 8.55 ? Math.pow(Math.sin(seg(t, 7.65, 8.55) * Math.PI * 2), 2) * 14 : 0;
  const H = [lerp(600, 324, k) + sway * (1 - k), lerp(470, 1014, k) + lick], C1 = [lerp(700, 760, k), lerp(880, 640, k)], C2 = [lerp(612, 380, k) + sway * .5, lerp(650, 640, k)];
  const d = `M722 1150 C ${f1(C1[0])} ${f1(C1[1])} ${f1(C2[0])} ${f1(C2[1])} ${f1(H[0])} ${f1(H[1])}`;
  $('gN1').setAttribute('d', d); $('gN2').setAttribute('d', d);
  const rot = lerp(0, -57, k) + Math.sin(t * 2) * 2;
  $('gHead').setAttribute('transform', `translate(${f1(H[0])} ${f1(H[1])}) rotate(${f1(rot)})`);
  const tg = t > 7.65 && t < 8.6 ? Math.sin(seg(t, 7.65, 8.6) * Math.PI) : 0;
  $('gTongue').setAttribute('transform', `translate(-182 42) scale(${tg.toFixed(2)}) rotate(${f1(Math.sin(t * 22) * 12 * tg)}) translate(182 -42)`);
  const bl = (t % 2.7) < .12 ? .1 : 1; $('gEye').setAttribute('transform', `translate(-78 -12) scale(1 ${bl}) translate(78 12)`);
  $('gTail').setAttribute('transform', `rotate(${f1(Math.sin(t * 3) * 12)} 1030 1170)`);
}
function elephant(t) {
  const P = { rest: [[500, 1340], [470, 1450], [520, 1490]], dip: [[520, 1340], [560, 1420], [596, 1452]], aim: [[480, 1250], [430, 1150], [470, 1110]], up: [[500, 1150], [470, 980], [540, 900]] };
  const mix = (A, B, k) => A.map((p, i) => [lerp(p[0], B[0][0] * 0 + B[i][0], k), lerp(p[1], B[i][1], k)]);
  let c = P.rest;
  if (t < 14.6) c = mix(P.rest, P.dip, sm(seg(t, 13.7, 14.4)));
  else if (t < 16.8) c = mix(P.dip, P.aim, eob(seg(t, 14.6, 15.4)));
  else if (t < 18.6) c = mix(P.aim, P.up, eob(seg(t, 17.6, 18.0)));
  else c = mix(P.up, P.rest, sm(seg(t, 18.8, 19.8)));
  const sw = Math.sin(t * 1.7) * 8, d = `M556 1262 C ${f1(c[0][0] + sw * .3)} ${f1(c[0][1])} ${f1(c[1][0] + sw)} ${f1(c[1][1])} ${f1(c[2][0] + sw)} ${f1(c[2][1])}`;
  $('eT1').setAttribute('d', d); $('eT2').setAttribute('d', d); $('eTip').setAttribute('cx', f1(c[2][0] + sw)); $('eTip').setAttribute('cy', f1(c[2][1]));
  $('eEar').setAttribute('transform', `translate(780 1225) scale(${(1 + Math.sin(t * 2.4) * .07 + (t > 17.6 && t < 18.6 ? Math.sin(seg(t, 17.6, 18.6) * Math.PI * 4) * .1 : 0)).toFixed(3)} 1) translate(-780 -1225)`);
  const bl = (t % 3.1) < .12 ? .1 : 1; $('eEye').setAttribute('transform', `translate(588 1172) scale(1 ${bl}) translate(-588 -1172)`);
  $('eTail').setAttribute('transform', `rotate(${f1(Math.sin(t * 2.2) * 10)} 1095 1280)`);
  // الرشّ: قطرات على قوس من الخرطوم إلى وجه سند (فوق ميراي المنحنية)
  let s = '';
  if (t > 15.45 && t < 16.9) { const r = rnd(3); const x0 = c[2][0] + sw, y0 = c[2][1], x1 = 262 - EX, y1 = 1270;
    for (let i = 0; i < 80; i++) { const born = 15.45 + r() * 1.05, l = (t - born) / .3; if (l < 0 || l > 1) continue; const jx = (r() - .5) * 40, jy = (r() - .5) * 40;
      const x = lerp(x0, x1 + jx, l), y = lerp(y0, y1 + jy, l) - Math.sin(l * Math.PI) * 120; s += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(7 + r() * 7)}" fill="#8fe0f6" stroke="#fff" stroke-width="3"/>`; }
    if (t > 15.75) for (let i = 0; i < 14; i++) { const a = r() * Math.PI * 2, l = ((t * 3 + r()) % 1); s += `<circle cx="${f1(262 - EX + Math.cos(a) * l * 110)}" cy="${f1(1270 + Math.sin(a) * l * 90)}" r="${f1(10 * (1 - l))}" fill="#bff0ff" opacity="${(1 - l).toFixed(2)}"/>`; } }
  if (t > 14.35 && t < 15.1) { const l = seg(t, 14.35, 15.1); for (let i = 0; i < 8; i++) { const a = -Math.PI * (.15 + i * .1); s += `<circle cx="${f1(595 + Math.cos(a) * l * 90)}" cy="${f1(1446 + Math.sin(a) * l * 90 + l * l * 80)}" r="${f1(8 * (1 - l))}" fill="#8fe0f6"/>`; } }
  $('eSpray').innerHTML = s;
  // ضفدع يقفز من الحوض حين يغطس الخرطوم، ويستقرّ على حافّته ينقنق
  const fj = seg(t, 14.35, 14.85), fx = lerp(600, 690, fj), fy = t < 14.35 ? 1470 : lerp(1450, 1452, fj) - Math.sin(fj * Math.PI) * 170, hide = t < 14.35;
  const hop2 = t > 18.4 && t < 18.8 ? Math.sin(seg(t, 18.4, 18.8) * Math.PI) * 60 : 0, sq2 = fj > .95 && t < 15.0 ? .2 : 0;
  $('frog').setAttribute('transform', `translate(${f1(fx)} ${f1(fy - hop2)}) scale(${(1 + sq2 * .5).toFixed(2)} ${(1 - sq2).toFixed(2)})`); $('frog').setAttribute('opacity', hide ? 0 : 1);
  const cr = [15.05, 15.5, 18.9].some(c => t > c && t < c + .3) ? 1 : 0; $('frogS').setAttribute('rx', cr * 16); $('frogS').setAttribute('ry', cr * 12);
  const rk = seg(t, 17.2, 17.9), rf = 1 - seg(t, 19.6, 20.2);
  $('eRain').innerHTML = rk > 0 && rf > 0 ? `<g opacity="${(.85 * rf).toFixed(2)}" filter="url(#claySm)">${['#ff8a7a', '#ffb36e', '#ffd36e', '#8fd99a', '#7fd0f2', '#c9b6ff'].map((col, i) => { const r = 330 - i * 26, c = 340 - EX; return `<path d="M${c - r} 1440 A ${r} ${r} 0 0 1 ${c + r} 1440" stroke="${col}" stroke-width="30" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${(1 - eob(rk)).toFixed(3)}"/>`; }).join('')}</g>` : '';
}
function monkey(t) {
  // 22.4–23.2 جالس يراقب ← يركض على الغصن ← يتدلّى ويخطف (24.22) ← يصعد ويأكل ← يصفّق
  const mk = $('mk'); let tr, armL, armR, ban = '', tail, eyeY = 0, mo = 'M-16 -122 Q 0 -110 16 -122';
  if (t < 23.6 || t > 24.62) {   // جالس على الغصن
    const run = sm(seg(t, 23.15, 23.6)), x = t < 24 ? lerp(640, 250, run) : 300, hop = t < 24 ? Math.abs(Math.sin(seg(t, 23.15, 23.6) * Math.PI * 3)) * 30 : 0;
    const land = t > 24.62 ? eob(seg(t, 24.62, 24.9)) : 1;
    tr = `translate(${f1(x)} ${f1(780 - hop)}) scale(${(2 - land).toFixed(3)} ${land.toFixed(3)})`;
    tail = 'M0 0 Q 70 30 60 90 Q 52 130 80 140';
    const eat = t > 24.7 && t < 26.9, clap = t > 27.2 && t < 28.6;
    if (eat) { const c = Math.abs(Math.sin(t * 7)); armL = `M-36 -88 Q -40 -110 -12 ${f1(-118 + c * 6)}`; armR = `M36 -88 Q 40 -110 12 ${f1(-118 + c * 6)}`;
      ban = banana(0, -112 + c * 6, -90, (1 - seg(t, 25.0, 26.8) * .8) * .55, false, true); mo = `M-14 -124 Q 0 ${f1(-110 + c * 8)} 14 -124`; }
    else if (clap) { const c = Math.abs(Math.sin((t - 27.2) / BEAT * Math.PI)); armL = `M-36 -88 Q -60 -60 ${f1(lerp(-50, -6, c))} -60`; armR = `M36 -88 Q 60 -60 ${f1(lerp(50, 6, c))} -60`; mo = 'M-18 -124 Q 0 -100 18 -124'; }
    else { armL = 'M-36 -88 Q -56 -50 -40 -12'; armR = 'M36 -88 Q 56 -50 40 -12'; eyeY = t < 23.15 ? 8 : 0; }
    mk.setAttribute('transform', tr);
  } else {   // متدلٍّ من ذيله
    const l = seg(t, 23.6, 24.62), drop = eob(seg(t, 23.6, 24.0)), up = sm(seg(t, 24.3, 24.62)), L = 185 * drop * (1 - up) + 10;
    const phi = Math.sin(seg(t, 23.6, 24.3) * Math.PI) * -18;
    tr = `translate(200 790) rotate(${f1(phi)}) translate(0 ${f1(L)}) rotate(180)`;
    tail = `M0 0 Q -20 ${f1(-L * .5)} 0 ${f1(-L)}`;
    const reach = sm(seg(t, 23.95, 24.22)) * (1 - sm(seg(t, 24.3, 24.5)));
    armL = `M-36 -88 Q -60 ${f1(-120 - reach * 30)} ${f1(-30 - reach * 8)} ${f1(-150 - reach * 185)}`; armR = 'M36 -88 Q 56 -110 44 -140';
    if (t > 24.22) ban = banana(-34, -330 + (1 - reach) * 180, 160, .55, false);
    mk.setAttribute('transform', tr); mo = 'M-18 -124 Q 0 -104 18 -124';
  }
  $('mkTail').setAttribute('d', tail); $('mkAL').setAttribute('d', armL); $('mkAR').setAttribute('d', armR); $('mkBan').innerHTML = ban; $('mkMo').setAttribute('d', mo);
  $('mkEye').setAttribute('transform', `translate(0 ${eyeY})`);
  $('mkHead').setAttribute('transform', `rotate(${f1(Math.sin(t * 2.2) * 5)} 0 -100)`);
  // قلوب صغيرة حين يصفّق
  let h = ''; for (let i = 0; i < 5; i++) { const st = 27.3 + i * .25, k = (t - st) / 1.3; if (k < 0 || k > 1) continue; h += `<path transform="translate(${f1(320 + (i - 2) * 40 + Math.sin(k * 6 + i) * 14)} ${f1(640 - k * 220)}) scale(${(eob(k * 3) * .9).toFixed(2)})" d="M0 14 C-28 -4 -14 -28 0 -14 C14 -28 28 -4 0 14Z" fill="#ff7a9a" opacity="${(1 - k).toFixed(2)}" filter="url(#claySm)"/>`; }
  $('mkFx').innerHTML = h;
}
function penguins(t) {
  const xs = [600, 735, 870];
  xs.forEach((x0, i) => { const b = (t - 30.45) / BEAT, on = t > 30.45 && t < 33.0, ph = b * Math.PI + i * .4;
    let x = x0, y = GY, rot = on ? Math.sin(ph) * 11 : Math.sin(t * 2 + i) * 3, jy = on ? Math.abs(Math.sin(ph)) * 10 : 0, fl = on ? Math.abs(Math.sin(ph)) * 30 : 6 + Math.sin(t * 3 + i) * 6;
    if (t > 33.55) fl = Math.abs(Math.sin((t - 33.55) / BEAT * Math.PI)) * 50;
    if (i === 2 && t > 33.0) { const k = seg(t, 33.0, 33.45); rot = lerp(0, 80, sm(k)); x = lerp(x0, 1010, eio(k)); y = lerp(GY, 1488, k) - 60 * Math.sin(k * Math.PI); if (t > 33.45) { x = 1010 + (t - 33.45) * 30; y = 1488 + 40 * seg(t, 33.45, 33.7); rot = 80; } }
    const vis = i === 2 && t > 33.7 ? 0 : 1;
    $('p' + i).setAttribute('transform', `translate(${f1(x)} ${f1(y - jy)}) rotate(${f1(rot)})`); $('p' + i).setAttribute('opacity', vis);
    $('p' + i + 'fl').setAttribute('transform', `rotate(${f1(fl)} -56 -120)`); $('p' + i + 'fr').setAttribute('transform', `rotate(${f1(-fl)} 56 -120)`); });
  let s = ''; if (t > 33.45 && t < 34.6) { const l = seg(t, 33.45, 34.6), r = rnd(9); for (let i = 0; i < 16; i++) { const a = -Math.PI * (.1 + r() * .8), d = eob(l * 1.5) * (60 + r() * 90);
    s += `<circle cx="${f1(1030 + Math.cos(a) * d)}" cy="${f1(1475 + Math.sin(a) * d + l * l * 160)}" r="${f1(12 * (1 - l))}" fill="#8fe0f6" stroke="#fff" stroke-width="3"/>`; } }
  $('pSplash').innerHTML = s;
}
function lion(t) {
  const awake = t > 36.85 && t < 38.6, inh = sm(seg(t, 37.0, 37.3)) * (1 - sm(seg(t, 37.3, 37.45))), roar = sm(seg(t, 37.3, 37.45)) * (1 - sm(seg(t, 38.0, 38.3)));
  $('lBody').setAttribute('transform', `translate(50 -58) scale(1 ${(1 + Math.sin(t * 2.2) * .03).toFixed(3)}) translate(-50 58)`);
  $('lEyeC').setAttribute('opacity', awake ? 0 : 1); $('lEyeO').setAttribute('opacity', awake ? 1 : 0);
  if (t > 38.1 && t < 38.6) $('lEyeO').setAttribute('transform', 'translate(0 -16) scale(1 .4) translate(0 16)'); else $('lEyeO').removeAttribute('transform');
  const mane = 1 + roar * .2 - inh * .05 + (t > 37.3 && t < 37.7 ? Math.sin(seg(t, 37.3, 37.7) * Math.PI * 3) * .05 : 0);
  $('lMane').setAttribute('transform', `scale(${mane.toFixed(3)} ${(mane * (1 - roar * .04)).toFixed(3)})`);
  $('lMouthO').setAttribute('transform', `translate(0 ${f1(34 + roar * 14)}) scale(${(roar * 1.2).toFixed(3)} ${(roar * 1.3).toFixed(3)})`); $('lMouthC').setAttribute('opacity', roar > .1 ? 0 : 1);
  $('lHead').setAttribute('transform', `translate(-120 ${f1(-118 - roar * 30 + inh * 6)}) rotate(${f1(-inh * 8 + Math.sin(t * 1.1) * 2)}) scale(${(1 + roar * .12).toFixed(3)})`);
  const bub = t < 36.8 ? (Math.sin(t * 2.2) * .5 + .5) * 22 + 4 : 0; $('lBub').setAttribute('r', f1(bub));
  $('lTail').setAttribute('transform', `rotate(${f1(Math.sin(t * 1.8) * 8 + (awake ? Math.sin(t * 9) * 10 : 0))} 150 -30)`);
}
// ---------- seek ----------
function seek(t) {
  t = clamp(t, 0, DUR - 1e-4);
  const cx = camAt(t), whip = t > 38.9 && t < 39.9 ? Math.sin(seg(t, 38.9, 39.9) * Math.PI) : 0;
  $('whipB').setAttribute('stdDeviation', `${f1(whip * 60)} 0`); $('front').setAttribute('filter', whip > .01 ? 'url(#whip)' : ''); $('near').setAttribute('filter', whip > .01 ? 'url(#whip)' : 'url(#dofNear)');
  const z = 1.1 + Math.sin(t * .25) * .006 + (t < 2.4 ? sm(seg(t, 0, 2.4)) * .02 * (1 - seg(t, 2.0, 2.4)) : 0);
  $('camZ').setAttribute('transform', `translate(540 1420) scale(${z.toFixed(4)}) translate(-540 -1420)`);
  $('sunG').setAttribute('transform', `translate(${f1(860 - cx * .02)} 320)`); $('sunGlow').setAttribute('cx', f1(860 - cx * .02)); $('sunGlow').setAttribute('cy', 320);
  $('clouds').setAttribute('transform', `translate(${f1(-cx * .08 - t * 10)} 0)`);
  $('farG').setAttribute('transform', `translate(${f1(-cx * .15)} 0)`); $('midG').setAttribute('transform', `translate(${f1(-cx * .45)} 0)`);
  $('groundG').setAttribute('transform', `translate(${f1(-cx)} 0)`); $('nearG').setAttribute('transform', `translate(${f1(-cx * 1.3)} 0)`);
  ST.forEach((p, i) => { const dx = p - cx, vis = Math.abs(dx) < 1700; for (const L of ['b', 'f']) { const g = $(L + i); g.setAttribute('transform', `translate(${f1(dx)} 0)`); g.style.display = vis ? '' : 'none'; } });
  // البوابة: اهتزاز ترقّب ثم انفتاح مرن (وعند الختام تعود مغلقة لتلتفّ الحلقة على البداية)
  const op = eob(seg(t, .2, .62)) * (1 - seg(t, 38.9, 39.5)), wig = t < .2 ? Math.sin(t * 90) * 1.5 : 0;
  $('doorL').setAttribute('transform', `translate(396 0) scale(${(1 - op * .86).toFixed(3)} 1) translate(-396 0) rotate(${f1(wig)} 628 1300)`);
  $('doorR').setAttribute('transform', `translate(860 0) scale(${(1 - op * .86).toFixed(3)} 1) translate(-860 0) rotate(${f1(-wig)} 628 1300)`);
  if (Math.abs(ST[1] - cx) < 1700) giraffe(t);
  if (Math.abs(ST[2] - cx) < 1700) elephant(t);
  if (Math.abs(ST[3] - cx) < 1700) monkey(t);
  if (Math.abs(ST[4] - cx) < 1700) penguins(t);
  if (Math.abs(ST[5] - cx) < 1700) lion(t);
  kid('S', t); kid('M', t); props(t);
  $('fx').innerHTML = pops(t);
  $('grainSeed').setAttribute('seed', (Math.floor(t * 24) % 50) + 1);
  return true;
}
// تجهيز: إكسسوارات داخل رسم الشخصيتين (تتحرك مع الذراع/الرأس)
function setupKids() {
  const NS = 'http://www.w3.org/2000/svg', add = (parent, id, html) => { const g = document.createElementNS(NS, 'g'); g.id = id; g.innerHTML = html || ''; parent.appendChild(g); return g; };
  const headIn = $('SH').firstElementChild;
  add(headIn, 'sHair', `<path d="M232 790 l-26 -62 l46 34 l-2 -78 l44 58 l22 -74 l28 70 l34 -66 l12 74 l46 -52 l-8 70 l52 -30 l-30 70 Z" fill="url(#hairS)" stroke="#3a2416" stroke-width="6" stroke-linejoin="round"/>`);
  add($('S'), 'sWet');
  RIG.S.arm.R.prop = add($('SaR'), 'banS'); RIG.M.arm.L.prop = add($('MaL'), 'banML'); RIG.M.arm.R.prop = add($('MaR'), 'banMR');
  rigKid('S'); rigKid('M');
}
buildWorld(); setupKids();
window.seek = seek; window.DURATION = DUR; window.engineReady = Promise.resolve(true); seek(0);
