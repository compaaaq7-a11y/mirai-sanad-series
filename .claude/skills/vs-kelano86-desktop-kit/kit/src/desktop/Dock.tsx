// The Dock, laid out the way macOS does it: Finder always first, then the apps, a divider, and the
// Trash always last, as on a real Mac.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { AppIcon, APPS } from './icons';
import { SANS, SCREEN, type Rect } from './theme';
import { prog } from './time';
import { cubicIn, cubicOut, quadOut } from '../lib/ease';

export const DOCK = { icon: 66, gap: 10, pad: 9, bottom: 7, sep: 22 } as const;

/** Default Dock: the kit's apps, with Terminal for Claude Code. Pass `items` to change it. */
export const DEFAULT_DOCK = ['finder', 'chrome', 'notion', 'claude', 'terminal', 'blender', 'resolve', '|', 'trash'];

export function dockLayout(items: string[] = DEFAULT_DOCK) {
  const { icon, gap, pad, bottom, sep } = DOCK;
  const widths = items.map((id) => (id === '|' ? sep : icon));
  const inner = widths.reduce((a, b) => a + b, 0) + gap * (items.length - 1);
  const w = inner + pad * 2;
  const h = icon + pad * 2;
  const x = (SCREEN.w - w) / 2;
  const y = SCREEN.h - bottom - h;
  let cx = x + pad;
  const slots = items.map((id, i) => {
    const sw = widths[i];
    const s = { id, x: cx, y: y + pad, w: sw, h: icon, cx: cx + sw / 2, cy: y + pad + icon / 2 };
    cx += sw + gap;
    return s;
  });
  return { x, y, w, h, slots };
}

/** Where an app's icon sits, for cursor targets and windows that open from it. */
export function dockIcon(id: string, items: string[] = DEFAULT_DOCK): Rect & { cx: number; cy: number } {
  const s = dockLayout(items).slots.find((t) => t.id === id);
  if (!s) throw new Error(`dockIcon: ${id} is not in the Dock`);
  return s;
}

/** Height a launch bounce lifts the icon at frame f (macOS bounces while the app opens). */
function bounceLift(f: number, at: number, times: number) {
  const per = 15;
  const t = f - at;
  if (t < 0 || t >= per * times) return { lift: 0, squash: 0 };
  const k = t % per;
  const up = 7;
  const lift = k < up ? cubicOut(k / up) : 1 - cubicIn((k - up) / (per - up));
  const squash = k >= per - 2 ? 0.06 : 0;
  return { lift: lift * DOCK.icon * 0.42, squash };
}

export type DockProps = {
  items?: string[];
  /** Apps showing the running dot. A frame number means "running from this frame". */
  running?: Record<string, number | boolean>;
  /** Launch bounces: app id -> frame the bounce starts. */
  bounce?: Record<string, number>;
  bounces?: number;
  /** Name tooltips: app id -> [from, to] frames (the cursor hovering). */
  label?: Record<string, [number, number]>;
  /** Press state: app id -> frame of the click. */
  press?: Record<string, number>;
};

export const Dock: React.FC<DockProps> = ({ items = DEFAULT_DOCK, running = {}, bounce = {}, bounces = 2, label = {}, press = {} }) => {
  const f = useCurrentFrame();
  const L = dockLayout(items);
  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
      <div
        style={{
          position: 'absolute', left: L.x, top: L.y, width: L.w, height: L.h, borderRadius: 24,
          background: 'linear-gradient(180deg, rgba(58,58,62,0.42), rgba(36,36,40,0.46))',
          backdropFilter: 'blur(26px) saturate(170%)',
          boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.18), inset 0 1px 0 rgba(255,255,255,0.22), 0 10px 30px rgba(0,0,0,0.28)',
        }}
      />
      {L.slots.map((s) => {
        if (s.id === '|') {
          return <div key="sep" style={{ position: 'absolute', left: s.cx - 0.5, top: s.y + 6, width: 1, height: s.h - 12, background: 'rgba(255,255,255,0.28)' }} />;
        }
        const b = bounce[s.id] !== undefined ? bounceLift(f, bounce[s.id], bounces) : { lift: 0, squash: 0 };
        const p = press[s.id];
        const pressed = p !== undefined && f >= p && f < p + 6 ? 1 - Math.abs((f - p - 3) / 3) : 0;
        const run = running[s.id];
        const isRunning = run === true || (typeof run === 'number' && f >= run);
        const tip = label[s.id];
        const tipO = tip ? Math.min(prog(f, tip[0], tip[0] + 5, quadOut), 1 - prog(f, tip[1] - 4, tip[1])) : 0;
        return (
          <React.Fragment key={s.id}>
            <div
              style={{
                position: 'absolute', left: s.x, top: s.y, width: s.w, height: s.h,
                transform: `translateY(${-b.lift}px) scale(${1 + b.squash - pressed * 0.04}, ${1 - b.squash - pressed * 0.04})`,
                transformOrigin: '50% 100%',
                filter: `brightness(${1 - pressed * 0.25}) drop-shadow(0 3px 5px rgba(0,0,0,0.3))`,
              }}
            >
              <AppIcon id={s.id} size={DOCK.icon} />
            </div>
            {isRunning ? <div style={{ position: 'absolute', left: s.cx - 2.5, top: s.y + s.h + 3.5, width: 5, height: 5, borderRadius: 3, background: 'rgba(240,240,240,0.85)' }} /> : null}
            {tipO > 0 ? (
              <div
                style={{
                  position: 'absolute', left: s.cx, top: s.y - 46 - b.lift, transform: `translateX(-50%) translateY(${(1 - tipO) * 4}px)`, opacity: tipO,
                  padding: '5px 12px', borderRadius: 8, whiteSpace: 'nowrap',
                  background: 'rgba(40,40,42,0.82)', backdropFilter: 'blur(14px)',
                  boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.14), 0 6px 18px rgba(0,0,0,0.3)',
                  font: `500 15px/1.2 ${SANS}`, color: '#EDEDED',
                }}
              >
                {APPS[s.id]?.name ?? s.id}
              </div>
            ) : null}
          </React.Fragment>
        );
      })}
    </div>
  );
};
