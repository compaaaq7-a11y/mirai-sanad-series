# OrenCut #51 · 对比双分屏（滑动揭示）

TalkCraft `split-compare-slider` · 源工程 960×540 / 30 fps / 296 帧；720p 预览静音，整幅等比放大。

## 预览和编辑

- 解压后在桌面 Chrome / Edge 打开 `index.html` 可离线播放、跳转和导出静音 MP4。浏览器 Studio 的「标题」是额外的叠字；圆钮是分界指示，不是拖动控件。
- 真正可编辑的源码在 `Remotion/`。进入该目录，`npm ci` 后运行 `npm run studio`，在 Props 面板为 `Motion51` 改前/后图片 `srcBefore` / `srcAfter` 和胶囊标签 `labelBefore` / `labelAfter`。
- 建议将自己有权使用的两张同机位、同裁切图片放进 `public/`，props 填相对该目录的路径（不写 `public/`）。也接受 `data:` 与 HTTP(S) 地址；要离线渲染请优先使用本地文件。默认两个路径留空，运行时显示官方 demo 的同一张照片；只填一个路径或两边相同，自动分为「前/后」双色滤镜；填两张不同图时无滤镜，仍按同一比例同步缓推并以 `cover` 裁切。
- 实测示例：`npm run render -- Motion51 out/edit.mp4 --props=src/scenes/51/example-props.json`。
- `Motion51Alpha` 只移除白底，不抠掉满屏图片：主段仍随输入图片范围显示，原始错峰退场时出现 alpha，末尾透明。检查：`npm run still -- Motion51Alpha out/alpha.png --frame=282 --image-format=png`。
- `split-compare-slider.tsx` 保留原计时、缓动、裁切和阈值；只限定 CSS 作用域并可选移除白底。`SplitCompareSlider.tsx` 是 OrenCut 的默认 demo 素材、路径和 schema 适配层。舞台退场动作约在 9.48 s 完成，但合成按源码是 296 帧，不是按近似时间裁短。

## 来源和许可

- 动效：[TalkCraft 官方 demo](https://vincentwei1021.github.io/video-talkcraft/demos/split-compare-slider/index.html) / Vincent Wei，`TALKCRAFT-RECIPE.md` 和 `TALKCRAFT-LICENSE.txt` 随包。工具及源码适用 **PolyForm Noncommercial 1.0.0**，商业使用工具须事先取得作者授权。
- 默认照片：Christian Joudrey，[River beneath Yosemite cliffs](https://unsplash.com/photos/mWRR1xj95hg)，[Unsplash License](https://unsplash.com/license)。使用与原 demo 一字节无差的 Picsum 1043 裁切图，仅作为组件的默认比较示例；不作为图库出售或单独发放。源码和照片溯源与 SHA-256 见 `upstream.json`。
