// characters/poses.js: named poses for the presenters (June, Walt), so every film acts with the same fixed design.
// A pose is a function of u (seconds into the picture) that returns pose fields for drawPresenter (arms, hands, face, bob).
// Arms change on twos (held drawing, limited animation): anticipation → action → hold, so a 2 s picture always shows a pose change.
//   POSE.idle · POSE.walk · POSE.point · POSE.reach · POSE.pour · POSE.sip · POSE.cheer · POSE.slump · POSE.shrug · POSE.wave
//   faces (3+ expressions): 'neutral' · 'focus' · 'happy' · 'wow' · 'wink'
// usage: drawPresenter(g, { x, y, s, outfit: OUTFITS.june, ...POSE.point(u), face: 'focus' })   (or vHero in sets/vertical.js)
const pp = (u, a, b) => ss(seg(twos(u), a, b));                 // eased 0..1 between a and b seconds, on twos
const POSE = {
  idle: (u) => ({ y: Math.sin(twos(u) * 2.2) * 2, face: 'neutral' }),
  walk: (u) => { const w = Math.sin(twos(u) * 7);              // arm swing + a step bob (feet stay on the floor line)
    return { y: -Math.abs(w) * 8, armF: { a1: 1.3 + w * 0.35, a2: 1.5 + w * 0.3 }, armB: { a1: 1.86 - w * 0.35, a2: 1.7 - w * 0.3 }, face: 'happy' }; },
  point: (u) => { const p = pp(u, 0.1, 0.55); return { armF: { a1: lerp(1.3, -0.35, p), a2: lerp(1.52, -0.25, p) }, handF: p > 0.5 ? 'point' : 'open', look: [3 * p, -1] }; },
  pointUp: (u) => { const p = pp(u, 0.1, 0.55); return { armF: { a1: lerp(1.3, -0.9, p), a2: lerp(1.52, -0.8, p) }, handF: p > 0.5 ? 'point' : 'open', look: [2, -3 * p] }; },
  reach: (u) => { const p = pp(u, 0.1, 0.6); return { armF: { a1: lerp(1.3, 0.25, p), a2: lerp(1.52, 0.05, p) }, handF: p > 0.6 ? 'grip' : 'open', look: [3, 1] }; },
  pour: (u, k = 1) => ({ armF: { a1: 0.15, a2: -0.25 }, handF: 'grip', prop: { kind: 'pot', hand: 'F', s: 0.62, dy: 10, rot: lerp(0, 0.75, k * pp(u, 0.15, 0.7)) }, look: [3, 2] }),
  sip: (u) => { const p = pp(u, 0.2, 0.7); return { armF: { a1: lerp(1.0, 0.1, p), a2: lerp(-0.9, -1.9, p) }, handF: 'grip', prop: { kind: 'mug', hand: 'F', s: 0.5, steam: 1, dx: 4 }, face: p > 0.5 ? 'happy' : 'neutral' }; },
  cheer: (u) => { const p = pp(u, 0.05, 0.4), b = Math.sin(twos(u) * 6) * 0.12;
    return { y: -p * 14, armF: { a1: lerp(1.3, -1.1 + b, p), a2: lerp(1.52, -1.45, p) }, armB: { a1: lerp(1.86, -2.0 - b, p), a2: lerp(1.7, -1.7, p) }, handF: 'open', handB: 'open', face: 'happy' }; },
  slump: (u) => { const p = pp(u, 0.1, 0.5); return { y: p * 6, armF: { a1: 1.5, a2: 1.6 }, armB: { a1: 1.7, a2: 1.62 }, face: 'wow', look: [0, 3] }; },
  shrug: (u) => { const p = pp(u, 0.1, 0.5); return { armF: { a1: lerp(1.3, 0.6, p), a2: lerp(1.52, -0.6, p) }, armB: { a1: lerp(1.86, 2.5, p), a2: lerp(1.7, -2.5, p) }, handF: 'open', handB: 'open', face: 'wow' }; },
  wave: (u) => ({ armF: { a1: -0.9 + Math.sin(twos(u) * 7) * 0.25, a2: -1.4 + Math.sin(twos(u) * 7 + 1) * 0.3 }, handF: 'open', face: 'happy' }),
};
