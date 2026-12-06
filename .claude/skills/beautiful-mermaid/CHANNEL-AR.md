# beautiful-mermaid في قناتنا — دليل التكييف (اقرأه قبل SKILL.md)

تحوّل كود Mermaid (مخطط انسيابي، تسلسل، حالات، فئات، قاعدة بيانات) إلى SVG وPNG أنيقين بـ 13 سمة لونية.

## ما عدّلناه بعد المراجعة
- **`render.ts` الأصلي كان يثبّت حزمة npm تلقائياً** (`beautiful-mermaid`) عبر `child_process.execSync` إن لم يجدها، وهذا ممنوع عندنا. **حذفنا التثبيت التلقائي**، فأصبح السكربت يتوقف ويطلب الإذن.
- **الحزمة نفسها:** `beautiful-mermaid` 1.1.3 (رخصة MIT، مستودع `lukilabs/beautiful-mermaid`). **ثُبّتت بإذن المستخدم بعد مراجعتها:**
  - لا سكربتات تثبيت، ولا أوامر نظام، ولا اتصالات خفية.
  - تبعيتان فقط: `elkjs` و`entities`.
  - التثبيت بـ `--ignore-scripts`، والنسخة مثبّتة في `package.json`، و`node_modules/` مستثنى من git.
  - في جلسة جديدة: `cd .claude/skills/beautiful-mermaid && npm ci --ignore-scripts`.
- **`agent-browser`** غير موجود عندنا، فاستبدلناه بـ `scripts/shot.cjs` على Playwright المثبّت: `node scripts/shot.cjs diagram.html diagram.png 2`.
- **التشغيل:** `bun` مثبّت (`/root/.bun/bin/bun`)، فنشغّل به: `bun run scripts/render.ts -i x.mmd -o x -t catppuccin-latte`.

## متى نستعملها، ومتى نستعمل animated-svg
| الحاجة | الأداة |
|---|---|
| صورة ثابتة لمخطط: منشور شرح، مستند خمسات، README، صفحة خدمة | **beautiful-mermaid** (سريع من نص Mermaid) |
| مخطط **متحرك** بتعليق فصيح | `animated-svg`. ويمكن أن نكتب البنية بـ Mermaid أولاً لنتفق عليها، ثم نرسمها متحركة |
| رسمة توضيحية بشخصية «حِبر» | `ip-sketch` |

## العربية (مجرّبة: `examples/customer-journey-ar.*`)
- **السلسلة بالترتيب:**
  ```
  bun run scripts/render.ts -i x.mmd -o x -t catppuccin-latte
  bun run scripts/create-html.ts --svg x.svg --output x.html --arabic
  node scripts/shot.cjs x.html x.png 2
  ```
- **خيار `--arabic`** (أضفناه): يضع خط Scheherazade New، ويحذف استيراد خطوط Google من الـ SVG. **الحروف تتصل صحيحة.**
- **تجنّب السهم الراجع إلى العقدة الأولى**، فهو يقلب ترتيب المخطط كله (جرّبناه). اجعل العودة سهماً منقّطاً `-.->` إلى عقدة قريبة، أو إلى عقدة جديدة في الأسفل مثل «إعلانٌ جديد».
- **Mermaid يرسم من اليسار إلى اليمين:** للعربية نستعمل `graph RL` أو `TD`، ونضع النص العربي بين علامتي تنصيص: `A["إعلانُك"]`.
- **الخط:** نضيف إلى غلاف HTML خط Scheherazade (رقم 18) ونتحقق من تشكيل الحروف في PNG قبل التسليم. إن ظهرت الحروف مقطّعة نرجع إلى `animated-svg`، فهو مضبوط للعربية.
- **بعد الإنتاج:** نحذف الملفات الوسيطة (html و mmd) ونبقي SVG وPNG فقط.
