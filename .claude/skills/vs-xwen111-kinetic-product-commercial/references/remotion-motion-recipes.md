# Remotion 高定动效包装核心配方（Motion Recipes）

所有动画状态必须严格遵循确定性函数 `state = f(frame, fps, constants)`，不依赖跨帧可变状态。以下 7 个高定视觉模块共同决定了“奢侈品/全球旗舰广告”而非“普通模板”的观感。

---

## 1. 克制的权威缓动曲线（拒绝廉价橡皮弹簧）
高定商业广告很少用剧烈抖动的弹簧（`bounce`），而是依赖**爆发初速度 + 丝滑长刹车（`expoOut`）**：

```ts
export const expoOut = (t: number): number => {
  const x = Math.max(0, Math.min(1, t));
  return x === 1 ? 1 : 1 - Math.pow(2, -10 * x);
};

export const expoInOut = (t: number): number => {
  const x = Math.max(0, Math.min(1, t));
  if (x === 0 || x === 1) return x;
  return x < 0.5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2;
};
```

---

## 2. 逐字基线遮罩揭示（Staggered Slit-Mask）
每个字母独立包裹在 `overflow: hidden` 视窗中，错峰 `1.2–1.6` 帧从基线下方滑入，视觉利落如建筑机械闸门：

```tsx
{text.split('').map((char, idx) => {
  const p = expoOut((frame - (startFrame + idx * stagger)) / duration);
  return (
    <span key={idx} style={{ display: 'inline-block', overflow: 'hidden', paddingRight: '0.08em', paddingBottom: '0.06em' }}>
      <span style={{ display: 'inline-block', transform: `translateY(${(1 - p) * 112}%)`, opacity: Math.min(1, p * 2.4) }}>
        {char === ' ' ? '\u00A0' : char}
      </span>
    </span>
  );
})}
```

---

## 3. 斜向描边转实心扫掠（防斜体尾字裁角规则）
Beat 1 的招牌动效：底层为细描边字，顶层为同位置实心字并用斜切 `polygon` 自左向右扫掠。
**关键防坑**：斜切下边界落后上边界约 `18%`，因此扫掠进度 `fillPct` 必须推进至 `114%`，且在 `fillSweep >= 0.999` 时显式切回 `clipPath: 'none'`，彻底杜绝最后一个斜体字母右下角缺口：

```tsx
const fillSweep = expoInOut((frame - 16) / 16);
const fillPct = fillSweep * 114;

clipPath: fillSweep >= 0.999
  ? 'none'
  : `polygon(0 0, ${Math.min(116, fillPct + 8)}% 0, ${Math.max(0, fillPct - 10)}% 100%, 0 100%)`
```

---

## 4. 虚拟镜头速度曲线（与 FFmpeg 变速严格同频）
当视频片段本身已烘焙 `0..17f` 快切 → `17..55f` 子弹时间 → `55..70f` 快甩出时，Remotion 外层容器同步匹配分段变换曲线，让“镜头惯性”贯穿物理与后期：

```ts
let camScale = 1.03;
if (frame < 17) {
  const p = expoOut(frame / 17);
  camScale = 1.24 - p * 0.21; // 快切着陆急刹
} else if (frame < 55) {
  const p = (frame - 17) / 38;
  camScale = 1.03 + p * 0.04; // 子弹时间微呼吸推进
} else {
  const p = interpolate(frame, [55, 70], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) });
  camScale = 1.07 + p * 0.14; // 快甩切出加速
}
```

---

## 5. 双色建筑级左至右划像（Beat 2 → Beat 3A）
用 12 帧高速 `expoInOut` 推进 `clipPath: inset(0 ${(1 - wipeP) * 100}% 0 0)` 揭示下一幕，并在前沿精确叠加一条 `14px` 双色锐利细带（72% 品牌主色 + 28% 高亮霜白/香槟金），绝不用模糊大白块。

---

## 6. 正片叠底文字光影融合（Beat 3A）
在高调亮色影棚视频上叠加巨幅细描边字（`2.5px` stroke，透明填色）时，务必启用 `mixBlendMode: 'multiply'`：文字线条会自然压入亮面光影、在深色产品/液体上隐退融合，彻底摆脱“贴在视频表面”的割裂感。

---

## 7. 统一 35mm 电影颗粒与光学暗角（FilmFinish）
作为主合成最顶层（`zIndex: 90, pointerEvents: 'none'`），每 2 帧步进一次确定性 `<feTurbulence>` 种子（15fps 真实胶片颗粒感），叠加 `opacity: 0.042` 与 `mixBlendMode: 'overlay'`，并配 `radial-gradient` 轻量暗角（边缘 `0.24`），瞬间统一所有 AI 视频与矢量图层的摄影机质感。
