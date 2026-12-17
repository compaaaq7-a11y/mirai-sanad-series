// The easing curves the kit uses. Each maps progress 0..1 to eased progress 0..1.
export type Ease = (t: number) => number;

export const clamp = (x: number, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

export const linear: Ease = (t) => t;
export const quadIn: Ease = (t) => t * t;
export const quadOut: Ease = (t) => 1 - (1 - t) * (1 - t);
export const cubicIn: Ease = (t) => t * t * t;
export const cubicOut: Ease = (t) => 1 - Math.pow(1 - t, 3);
export const cubicInOut: Ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
