---
name: blender-mcp
description: التحكم المباشر في Blender الحيّ عبر MCP (mcp-for-blender 2.4.1، مثبّت ومُراجَع، التتبّع مطفأ) — بناء مشاهد ثلاثية الأبعاد خطوة خطوة مع رؤية النتيجة (look) وقراءة المشهد (get_scene_info) وتنفيذ bpy، ثم التصيير صوراً أو فيديو. استخدمها متى أردنا خلفيات وعوالم مكعبات وديكورات ومنتجات ثلاثية الأبعاد (إعلانات خمسات، حلقات المكعبات، لقطات منتج يتفكك)، أو قال المستخدم «blender mcp» أو «بلندر». ومجسّما سند وميراي المبنيان من الرسم v2 (`ads/characters/3d/`).
---

# Blender MCP — Blender حيّ يتحكم به Claude

## التشغيل (كل جلسة)
1. **شغّل Blender بالإضافة** (في الحاوية لا توجد شاشة، فيعمل على شاشة افتراضية xvfb):
   ```bash
   bash .claude/skills/blender-mcp/start_blender.sh          # أو: ... start_blender.sh path/file.blend
   ```
   ينتظر حتى `Blender MCP ready on localhost:9876`؛ السجل `/tmp/blendermcp.log`.
2. **خادم MCP** معرّف في `.mcp.json` (`uvx mcp-for-blender==2.4.1`، التتبّع مطفأ) ويُحمَّل مع بداية الجلسة بعد موافقة المستخدم على خادم المشروع. أدواته تظهر باسم `mcp__blender__*`.
   - إن لم تظهر الأدوات في الجلسة: `python3 .claude/skills/blender-mcp/mcp_call.py steps.py` (ملف الخطوات يستدعي `call("execute_blender_code", {"code": ...})`).

## الأدوات التي نستعملها (مجانية ومحلية)
| الأداة | الاستعمال |
|---|---|
| `execute_blender_code` | تنفيذ bpy داخل Blender الحيّ (بناء، مواد، إضاءة، كاميرا، تصيير) |
| `get_scene_info` | قراءة المشهد (الكائنات، المواقع، الأحجام) قبل التعديل وبعده |
| `look` | لقطة للمشهد من زوايا لأتحقق بعيني قبل التصيير |
| `get_addon_status` | حالة الاتصال |
| `search_assets` / `import_asset` بمصدر **polyhaven** أو **polypizza** أو **sketchfab** | أصول مجانية (CC0 من Poly Haven؛ تحقق من ترخيص كل نموذج Sketchfab/Poly Pizza — فقط CC0/CC BY مع سطر النسبة). مواقعها غير مفتوحة في شبكة البيئة: تحتاج موافقة المستخدم على فتحها عند أول حاجة فعلية |

### دروس من التجربة الأولى
- **ممنوع** `bpy.ops.wm.read_factory_settings` (يقطع الاتصال، والإضافة ترفضه)؛ لمشهد فارغ: `bpy.ops.wm.read_homefile(use_empty=True)`.
- لا يوجد `bpy.context.object` داخل الأوامر المنفَّذة؛ استعمل `bpy.context.view_layer.objects.active` بعد كل `primitive_*_add`.
- الألوان تخرج باهتة بالافتراضي (AgX/Filmic): `scene.view_settings.view_transform = "Standard"` للألوان الصريحة الطفولية.
- للقطات 9:16: `resolution_x=1080, resolution_y=1920`، والكاميرا أبعد ~35٪ (قاعدة المشروع). EEVEE أسرع بكثير من Cycles على المعالج.
- مثال المشهد المُجرَّب (بيت وأشجار مكعبات): `example/scene.png`.

## ممنوع / مدفوع — لا تستعمل بلا إذن صريح من المستخدم
- `generate_3d`, `generate_image`, `generate_video`, `generate_gaussian_world` (Hyper3D Rodin، Meshy، Tripo، Hunyuan، fal.ai، World Labs): **خدمات مدفوعة بمفاتيح وترفع ملفاتنا لخوادمهم**. وأي «تجربة مجانية» بمفتاح مشترك (`set_hyper3d_free_trial_api_key`) ممنوعة أيضاً.
- «Premium» في الإضافة (`premium_activate`): اشتراك مدفوع — لا.
- `record_trajectory_feedback` وموافقة التتبّع (`telemetry_consent`): تبقى **مطفأة** (ترسل الأوامر واللقطات لخوادمهم). المتغيرات `DISABLE_TELEMETRY=1` و`BLENDERMCP_NO_UPDATE_CHECK=1` مضبوطة في `.mcp.json` و`start_blender.sh`.
- لا تحديث تلقائي للإضافة: النسخة في `vendor/blendermcp_addon.py` هي التي راجعناها سطراً سطراً (sha256 `c053af91…e176`، مطابقة لـ PyPI 2.4.1 وللمستودع commit 76da658). التحديث = مراجعة جديدة بإذن المستخدم.
- **سند وميراي:** فقط المجسّمان المبنيان من الرسم الرسمي v2 (`ads/characters/3d/build_chars3d.py` ← `sanad.glb`/`mirai.glb`). لا صور حقيقية ولا توليد من صور (قرار المستخدم، 2 ديسمبر 2026).

## علاقتها بمهاراتنا الأخرى
- `rigging`: سكربتات Blender بلا واجهة (هيكل، أوزان، رقص، GLB) — للأعمال الطويلة المؤتمتة. `blender-mcp`: للبناء التفاعلي خطوة خطوة مع رؤية النتيجة.
- `salam-skill/blocks` (three.js): نصدّر من Blender GLB ونعرضه هناك، أو نصيّر من Blender مباشرة.

## المصدر والترخيص
github.com/ahujasid/mcp-for-blender (≈36k نجمة) — GPL-3.0 / MIT (`vendor/LICENSE-*`). يحتاج Blender ≥ 3.0 (عندنا 4.0.2) و`python3-requests` و`xvfb` (في سكربت إعداد البيئة).
