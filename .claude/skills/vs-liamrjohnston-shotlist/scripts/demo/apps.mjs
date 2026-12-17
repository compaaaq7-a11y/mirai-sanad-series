// Renders the demo screenshots used by the app-style shots (public/demo/html/*.html to public/demo/apps/*.png).
import fs from 'node:fs';
import path from 'node:path';
import {htmlToPng} from '../lib/html-to-png.mjs';

export default async function run({demoDir}) {
  fs.mkdirSync(path.join(demoDir, 'apps'), {recursive: true});
  await htmlToPng(path.join(demoDir, 'html', 'plan-card.html'), path.join(demoDir, 'apps', 'plan-card.png'), 632, 2143, 1);
}
