/**
 * Builds the SVG of one frame of the animation at second `t`: applies the tracks to the drawing's <g id>
 * groups and adds the finish (vignette and grain). Everything lives in one function so the HTML preview can
 * copy the code with toString().
 */
export function frameSVG(anim, format, t) {
  const SCREENS = { "9:16": [1080, 1920], "16:9": [1920, 1080] };
  const [w, h] = SCREENS[format] || SCREENS["9:16"];
  const CURVES = {
    linear: (p) => p,
    "ease-in": (p) => p * p * p,
    "ease-out": (p) => 1 - (1 - p) ** 3,
    "ease-in-out": (p) => (p < 0.5 ? 4 * p * p * p : 1 - (-2 * p + 2) ** 3 / 2),
  };
  const DEFAULTS = { x: 0, y: 0, rotate: 0, scale: 1, scaleX: 1, scaleY: 1, opacity: 1 };
  const round = (n) => Math.round(n * 100) / 100;
  const escape = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

  const cycleTime = (track, time) => {
    if (track.repeatUntil === undefined || !track.keyframes.length) return time;
    const ts = track.keyframes.map((k) => k.t);
    const start = Math.min(...ts);
    const period = Math.max(...ts) - start;
    if (period <= 0 || time <= start) return time;
    if (time >= track.repeatUntil) return start;
    return start + ((time - start) % period);
  };

  const valueAt = (track, prop, time) => {
    const tc = cycleTime(track, time);
    const ks = track.keyframes.filter((k) => typeof k[prop] === "number").sort((a, b) => a.t - b.t);
    if (!ks.length) return DEFAULTS[prop];
    if (tc <= ks[0].t) return ks[0][prop];
    const last = ks[ks.length - 1];
    if (tc >= last.t) return last[prop];
    const i = ks.findIndex((k) => k.t > tc);
    const a = ks[i - 1];
    const b = ks[i];
    const p = CURVES[track.easing || "ease-in-out"]((tc - a.t) / (b.t - a.t || 1));
    return a[prop] + (b[prop] - a[prop]) * p;
  };

  let body = anim.svg;
  for (const track of anim.tracks || []) {
    const v = (p) => valueAt(track, p, t);
    const [ox, oy] = track.origin || [0, 0];
    const s = v("scale");
    const transform =
      `translate(${round(v("x"))} ${round(v("y"))}) translate(${ox} ${oy}) rotate(${round(v("rotate"))}) ` +
      `scale(${round(s * v("scaleX"))} ${round(s * v("scaleY"))}) translate(${-ox} ${-oy})`;
    const op = round(Math.min(1, Math.max(0, v("opacity"))));
    const opening = new RegExp(`<g\\b([^>]*?\\s)id=(["'])${escape(track.target)}\\2([^>]*?)(/?)>`, "g");
    body = body.replace(
      opening,
      (_m, before, q, after, close) =>
        `<g${before}id=${q}${track.target}${q}${after} transform="${transform}"${op < 1 ? ` opacity="${op}"` : ""}${close}>`,
    );
  }

  const vignette =
    anim.vignette === false
      ? ""
      : `<radialGradient id="__vignette" cx="50%" cy="50%" r="72%"><stop offset="55%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#000" stop-opacity="0.6"/></radialGradient>` +
        `<rect width="${w}" height="${h}" fill="url(#__vignette)"/>`;
  const grain =
    anim.grain === false
      ? ""
      : `<filter id="__grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="${Math.floor(t * 24) % 97}" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>` +
        `<rect width="${w}" height="${h}" filter="url(#__grain)" opacity="0.07"/>`;

  return (
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">` +
    `<rect width="${w}" height="${h}" fill="${anim.background}"/>${body}${vignette}${grain}</svg>`
  );
}
