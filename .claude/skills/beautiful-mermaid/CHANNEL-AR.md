# beautiful-mermaid في قناتنا — دليل التكييف (اقرأه قبل SKILL.md)

تحوّل كود Mermaid (مخطط انسيابي، تسلسل، حالات، فئات، قاعدة بيانات) إلى SVG وPNG أنيقين بـ 13 سمة لونية.

## ما عدّلناه بعد المراجعة
- **`render.ts` الأصلي كان يثبّت حزمة npm تلقائياً** (`beautiful-mermaid`) عبر `child_process.execSync` إن لم يجدها، وهذا ممنوع عندنا. **حذفنا التثبيت التلقائي**، فأصبح السكربت يتوقف ويطلب الإذن.
- **الحزمة نفسها:** `beautiful-mermaid` بنسختها 1.1.3، رخصتها MIT، ومستودعها `lukilabs/beautiful-mermaid`. **غير مثبّتة**، وتُثبَّت فقط بإذن المستخدم: `cd .claude/skills/beautiful-mermaid && npm install beautiful-mermaid@1.1.3`، بعد مراجعة الحزمة.
- **`agent-browser`** غير موجود عندنا، فاستبدلناه بـ `scripts/shot.cjs` على Playwright المثبّت: `node scripts/shot.cjs diagram.html diagram.png 2`.
- **التشغيل:** `bun` مثبّت (`/root/.bun/bin/bun`)، فنشغّل به: `bun run scripts/render.ts -i x.mmd -o x -t catppuccin-latte`.

## متى نستعملها، ومتى نستعمل animated-svg
| الحاجة | الأداة |
|---|---|
| صورة ثابتة لمخطط: منشور شرح، مستند خمسات، README، صفحة خدمة | **beautiful-mermaid** (سريع من نص Mermaid) |
| مخطط **متحرك** بتعليق فصيح | `animated-svg`. ويمكن أن نكتب البنية بـ Mermaid أولاً لنتفق عليها، ثم نرسمها متحركة |
| رسمة توضيحية بشخصية «حِبر» | `ip-sketch` |

## العربية
- **Mermaid يرسم من اليسار إلى اليمين:** للعربية نستعمل `graph RL` أو `TD`، ونضع النص العربي بين علامتي تنصيص: `A["إعلانُك"]`.
- **الخط:** نضيف إلى غلاف HTML خط Scheherazade (رقم 18) ونتحقق من تشكيل الحروف في PNG قبل التسليم. إن ظهرت الحروف مقطّعة نرجع إلى `animated-svg`، فهو مضبوط للعربية.
- **بعد الإنتاج:** نحذف الملفات الوسيطة (html و mmd) ونبقي SVG وPNG فقط.
