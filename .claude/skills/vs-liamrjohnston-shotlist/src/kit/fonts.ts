// Fonts are not bundled. Clash Display (titles) and Satoshi (interface text) load at runtime from Fontshare;
// if the network is unavailable the system fallback stacks below are used and rendering carries on.
import {continueRender, delayRender} from 'remotion';

const CSS = 'https://api.fontshare.com/v2/css?f[]=clash-display@600&f[]=satoshi@400,500,700&display=swap';
export const TITLE_FAMILY = '"Clash Display", "Helvetica Neue", Arial, sans-serif';
export const UI_FAMILY = 'Satoshi, "Helvetica Neue", Arial, sans-serif';
export const MONO_FAMILY = 'ui-monospace, "SF Mono", Menlo, Consolas, monospace';

let started = false;
export const loadFonts = () => {
  if (started || typeof document === 'undefined') return;
  started = true;
  const handle = delayRender('Loading fonts');
  const done = () => continueRender(handle);
  const timer = setTimeout(done, 6000);
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.href = CSS;
  link.onload = () => {
    Promise.all([
      document.fonts.load('600 40px "Clash Display"'),
      document.fonts.load('400 40px Satoshi'),
      document.fonts.load('700 40px Satoshi'),
    ]).catch(() => undefined).finally(() => {clearTimeout(timer); done();});
  };
  link.onerror = () => {clearTimeout(timer); done();};
  document.head.appendChild(link);
};
loadFonts();
