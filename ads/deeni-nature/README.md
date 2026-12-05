# آيات على مناظر طبيعية (9:16) — لحالات واتساب وتيك توك

مقاطع طبيعية حقيقية من **Mixkit** (رخصة Mixkit Stock Video Free License: استعمال تجاري مسموح بلا نسبة إلزامية؛ لا نعيد توزيع المقطع الخام وحده، لذلك لا نحفظ المقاطع الخام في المستودع). كل المقاطع عمودية أصلاً (720×1280) ومكبّرة إلى 1080×1920، بلا أشخاص، وبلا تعتيم (وضوح النص بظلّ ناعم حول الحروف فقط).

| الفيديو | الآية | المشهد | مصدر Mixkit |
|---|---|---|---|
| `01-tumaninah.mp4` | ﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾ الرعد ٢٨ | رصيف خشبي فوق ماء ساكن | wooden-pier-over-a-body-of-water-1197 |
| `02-yusr.mp4` | ﴿إِنَّ مَعَ الْعُسْرِ يُسْرًا﴾ الشرح ٦ | شمس تشرق من خلف التلال (المقطع معكوس: غروب ← شروق) | sun-hiding-between-hills-on-the-horizon-3980 |
| `03-adhkurkum.mp4` | ﴿فَاذْكُرُونِي أَذْكُرْكُمْ﴾ البقرة ١٥٢ | أمواج متتابعة في الماء | waves-in-the-water-1164 |
| `04-zidni-ilma.mp4` | ﴿وَقُل رَّبِّ زِدْنِي عِلْمًا﴾ طه ١١٤ | سماء مكتظة بالنجوم | space-covered-by-abundant-stars-10407 |

## مكتبة الخلفيات الطبيعية (طلب المستخدم 4 ديسمبر: الشروق والغروب والطيور والشلالات — للأعمال الدينية وغيرها)
كلها عمودية من Mixkit، بلا أشخاص. **كل مقطع لعمل واحد فقط**؛ المستعمَل مُعلَّم باسم العمل.

| الفئة | المقطع | الحالة |
|---|---|---|
| شروق | sun-setting-or-rising-over-palm-trees-1170 | بِرّ الوالدين |
| شروق | sun-over-hills-1183 | التبسّم |
| شروق | meadow-covered-with-grass-and-trees-in-the-blazing-sun-40657 | ⚠️ الكاميرا تتحرك — لا يُستعمل |
| شروق | sun-hiding-between-hills-on-the-horizon-3980 (معكوس) | آية اليُسر 02 |
| غروب | the-sun-hiding-on-the-horizon-3133 | التوحيد |
| غروب | palm-tree-in-front-of-the-sun-1191 | حسن الجوار (كاميرا ثابتة) |
| غروب | silhouette-of-a-lighthouse-during-sunset-3981 | متاح |
| غروب | lake-on-the-outskirts-of-a-big-city-at-sunset-40651 | متاح |
| طيور | birds-soaring-above-a-rocky-cliff-and-green-foliage-100177 | صلة الرحم |
| طيور | two-birds-on-the-shore-of-a-lake-in-the-40737 | متاح |
| طيور | lagoon-dock-with-seagulls-101210 | متاح |
| طيور | a-seagull-and-a-boat-at-sea-in-slow-motion-1200 | متاح |
| شلال | cascading-waterfall-amid-lush-green-foliage-100170 | الحسنات |
| شلال | cascading-waterfall-with-lush-greenery-100176 | متاح |
| شلال | waterfall-amidst-lush-green-hills-100173 | متاح |
| شلال | waterfall-between-green-hills-100174 | متاح |
| أخرى | tree-reflected-in-a-pond-1202 · clouds-traveling-slowly-with-the-wind-in-the-blue-sky-21582 · a-foggy-morning-in-the-forest-2187 · snow-falling-in-a-pine-forest-3352 · mist-at-the-base-of-a-snowy-mountain-3308 · moon-in-the-sky-at-the-evening-1938 · leaf-with-water-droplets-close-up-100916 · skyward-view-through-lush-trees-and-clouds-100175 · glowing-sun-through-a-tree-3979 · wind-moving-the-high-branches-of-a-tree-3984 · white-flowers-in-the-breeze-1187 | متاح |

الاستعمال في محرّك «أمرٌ وأثر»: `"bgMixkit": "<الاسم-الرقم>"` في spec.json (و`"bgReverse": true` لعكس الغروب إلى شروق). في هذا الوضع تختفي البطاقة الوسطى ويتوسّط الشرحُ الصورة (طلب المستخدم).
(الرابط: `https://mixkit.co/free-stock-video/<الاسم>/` — بحث عمودي: `https://mixkit.co/free-stock-video/discover/<كلمة>/?orientation=vertical`)

البناء: `overlay.html` (طبقة الآية الشفافة) + ffmpeg (تكبير، ظهور واختفاء ناعم). الصوت: فيصل (مكنة) — كل آية تُتلى مرتين (1.3 ث و5.8 ث)، بلا موسيقى ولا مؤثرات. التسجيل في `docs/voices/library/فيصل/deeni-nature-4ayat/`.
