// Draws 16 simple original SVG logos into public/demo/logos.
import fs from 'node:fs';
import path from 'node:path';

const marks = {
  acme: (c) => `<rect x="40" y="40" width="176" height="176" rx="44" fill="${c[0]}"/><path d="M92 176 L128 80 L164 176 M104 148 H152" stroke="#fff" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`,
  nova: (c) => `<path d="M128 24 L152 104 L232 128 L152 152 L128 232 L104 152 L24 128 L104 104 Z" fill="${c[0]}"/><circle cx="128" cy="128" r="22" fill="#fff"/>`,
  orbit: (c) => `<circle cx="128" cy="128" r="42" fill="${c[0]}"/><ellipse cx="128" cy="128" rx="104" ry="40" fill="none" stroke="${c[1]}" stroke-width="12" transform="rotate(-28 128 128)"/><circle cx="214" cy="92" r="14" fill="${c[1]}"/>`,
  pulse: (c) => `<rect x="24" y="24" width="208" height="208" rx="104" fill="${c[0]}"/><path d="M52 132 H92 L112 80 L142 180 L162 132 H204" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`,
  kite: (c) => `<path d="M128 24 L224 112 L128 232 L32 112 Z" fill="${c[0]}"/><path d="M128 24 L128 232 M32 112 H224" stroke="#fff" stroke-opacity=".6" stroke-width="8"/>`,
  ember: (c) => `<path d="M128 24 C160 80 212 104 196 168 C186 208 156 232 128 232 C96 232 66 208 60 168 C54 128 92 112 100 72 C116 90 120 100 128 24 Z" fill="${c[0]}"/><path d="M128 120 C146 150 164 164 154 192 C148 208 138 214 128 214 C116 214 106 206 104 190 C102 168 122 154 128 120 Z" fill="${c[1]}"/>`,
  flux: (c) => `<path d="M28 84 C70 40 108 128 128 128 C148 128 186 40 228 84 M28 172 C70 128 108 216 128 216 C148 216 186 128 228 172" stroke="${c[0]}" stroke-width="22" fill="none" stroke-linecap="round"/>`,
  glint: (c) => `<rect x="36" y="36" width="184" height="184" rx="28" fill="${c[0]}" transform="rotate(45 128 128)"/><path d="M128 64 V192 M64 128 H192" stroke="#fff" stroke-width="12" stroke-linecap="round"/>`,
  harbor: (c) => `<path d="M40 148 H216 L192 204 H64 Z" fill="${c[0]}"/><path d="M128 40 V148 M128 48 L192 140 H128 Z" stroke="${c[1]}" stroke-width="10" fill="${c[1]}" stroke-linejoin="round"/>`,
  ion: (c) => `<circle cx="128" cy="128" r="96" fill="none" stroke="${c[0]}" stroke-width="22"/><circle cx="128" cy="128" r="30" fill="${c[1]}"/><path d="M128 20 V56 M128 200 V236 M20 128 H56 M200 128 H236" stroke="${c[0]}" stroke-width="12" stroke-linecap="round"/>`,
  jolt: (c) => `<path d="M148 20 L60 140 H116 L100 236 L196 108 H138 Z" fill="${c[0]}" stroke="${c[1]}" stroke-width="6" stroke-linejoin="round"/>`,
  lumen: (c) => `<circle cx="128" cy="128" r="52" fill="${c[0]}"/>${Array.from({length: 8}, (_, i) => `<line x1="128" y1="30" x2="128" y2="58" stroke="${c[1]}" stroke-width="14" stroke-linecap="round" transform="rotate(${i * 45} 128 128)"/>`).join('')}`,
  mosaic: (c) => `<rect x="32" y="32" width="88" height="88" rx="14" fill="${c[0]}"/><rect x="136" y="32" width="88" height="88" rx="44" fill="${c[1]}"/><rect x="32" y="136" width="88" height="88" rx="44" fill="${c[1]}"/><rect x="136" y="136" width="88" height="88" rx="14" fill="${c[0]}"/>`,
  nimbus: (c) => `<path d="M72 188 C32 188 24 138 64 128 C60 84 112 64 134 98 C164 74 206 100 196 140 C232 144 232 188 196 188 Z" fill="${c[0]}"/>`,
  onyx: (c) => `<path d="M128 28 L212 76 V180 L128 228 L44 180 V76 Z" fill="${c[0]}"/><path d="M128 28 V228 M44 76 L212 180 M212 76 L44 180" stroke="${c[1]}" stroke-opacity=".7" stroke-width="7"/>`,
  prism: (c) => `<path d="M128 36 L216 200 H40 Z" fill="${c[0]}"/><path d="M128 36 L170 200 H86 Z" fill="${c[1]}" fill-opacity=".85"/>`,
};
const colors = {
  acme: ['#FF5A36', '#fff'], nova: ['#8B5CF6', '#fff'], orbit: ['#22D3EE', '#F8FAFC'], pulse: ['#F43F5E', '#fff'], kite: ['#FACC15', '#fff'], ember: ['#FB923C', '#FEF08A'],
  flux: ['#34D399', '#fff'], glint: ['#60A5FA', '#fff'], harbor: ['#38BDF8', '#F1F5F9'], ion: ['#A78BFA', '#F0ABFC'], jolt: ['#FDE047', '#F59E0B'], lumen: ['#FBBF24', '#FDE68A'],
  mosaic: ['#F472B6', '#818CF8'], nimbus: ['#E2E8F0', '#fff'], onyx: ['#475569', '#CBD5E1'], prism: ['#2DD4BF', '#BAE6FD'],
};
export default async function run({demoDir}) {
  fs.mkdirSync(path.join(demoDir, 'logos'), {recursive: true});
  for (const id of Object.keys(marks)) {
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">${marks[id](colors[id])}</svg>\n`;
    fs.writeFileSync(path.join(demoDir, 'logos', `${id}.svg`), svg);
  }
}
