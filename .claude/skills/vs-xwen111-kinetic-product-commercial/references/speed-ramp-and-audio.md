# 速度曲线烘焙与三轨混音命令配方（FFmpeg + Freesound）

本参考文件提供可直接执行的 FFmpeg 配方，解决两大痛点：
1. 让视频镜头具备真实的**先快 → 子弹时间升格 → 快甩出**运动速度曲线，同时**保留视频模型原生音轨严格同步**；
2. 对真实录制 SFX 做毫秒级去静音裁切、截取商业配乐最高能段落，并对最终成片做广播级防削波母带限幅。

---

## 1. 视频 + 原声同步速度曲线烘焙（Speed Ramp）

在送入 Remotion 前，用 `split + trim + setpts` 配合 `asplit + atrim + atempo` 烘焙三段式速度曲线（30fps，CRF 16 近无损中间片）：

### 配方 A：疾速切入 (`2.4x`) → 子弹时间升格 (`0.50x`) → 快甩切出 (`2.0x`)
适合 Beat 2（主色喷涌/高速环绕）与 Beat 3A（画廊白棚失重浪花）：

```powershell
# 注意：FFmpeg 单级 atempo 范围是 [0.5, 2.0]，超过 2.0 需串联两级（如 2.4x = atempo=2.0,atempo=1.2）
ffmpeg -y -i input.mp4 -filter_complex `
  "[0:v]split=3[v1][v2][v3];`
   [v1]trim=0.1:1.5,setpts=(PTS-STARTPTS)/2.4[p1];`
   [v2]trim=1.5:2.4,setpts=(PTS-STARTPTS)/0.50[p2];`
   [v3]trim=2.4:3.6,setpts=(PTS-STARTPTS)/2.0[p3];`
   [p1][p2][p3]concat=n=3:v=1:a=0,fps=30[vout];`
   [0:a]asplit=3[a1][a2][a3];`
   [a1]atrim=0.1:1.5,asetpts=PTS-STARTPTS,atempo=2.0,atempo=1.2[pa1];`
   [a2]atrim=1.5:2.4,asetpts=PTS-STARTPTS,atempo=0.50[pa2];`
   [a3]atrim=2.4:3.6,asetpts=PTS-STARTPTS,atempo=2.0[pa3];`
   [pa1][pa2][pa3]concat=n=3:v=0:a=1[aout]" `
  -map "[vout]" -map "[aout]" -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac output_ramped.mp4
```

### 配方 B：物理起势加速 (`2.2x`) → 撞击冲击 (`1.6x`) → 高潮液冠子弹时间 (`0.78x`)
适合 Beat 3B（本身已带高速动作与慢动作的纯动作视频，强化节奏反差）：

```powershell
ffmpeg -y -i icedrop.mp4 -filter_complex `
  "[0:v]split=3[v1][v2][v3];`
   [v1]trim=0.2:2.0,setpts=(PTS-STARTPTS)/2.2[p1];`
   [v2]trim=2.0:2.6,setpts=(PTS-STARTPTS)/1.6[p2];`
   [v3]trim=2.6:4.4,setpts=(PTS-STARTPTS)/0.78[p3];`
   [p1][p2][p3]concat=n=3:v=1:a=0,fps=30[vout];`
   [0:a]asplit=3[a1][a2][a3];`
   [a1]atrim=0.2:2.0,asetpts=PTS-STARTPTS,atempo=2.0,atempo=1.1[pa1];`
   [a2]atrim=2.0:2.6,asetpts=PTS-STARTPTS,atempo=1.6[pa2];`
   [a3]atrim=2.6:4.4,asetpts=PTS-STARTPTS,atempo=0.78[pa3];`
   [pa1][pa2][pa3]concat=n=3:v=0:a=1[aout]" `
  -map "[vout]" -map "[aout]" -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac icedrop_ramped.mp4
```

> **如果源视频没有音轨**：删去 `[0:a]...` 分支并只 `-map "[vout]"` 即可；但只要视频模型自带有效原声（`volumedetect` 峰值高于 `-25 dB`），强烈建议保留并在 Remotion 中给到 `volume={0.85}` 以上。

---

## 2. Freesound 实录音效测时与去静音裁切

每条下载的实录音效在进时间轴前，必须先检测头部静音，否则音效会比画面晚半拍：

```powershell
# 批量探测每条音效的真实起音时刻（silence_end）
Get-ChildItem sfx\*.mp3 | ForEach-Object {
  $dur = ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 $_.FullName
  $sil = ffmpeg -i $_.FullName -af "silencedetect=noise=-35dB:d=0.05" -f null NUL 2>&1 | Select-String "silence_end"
  Write-Output "$($_.Name) | dur=${dur}s | $($sil -join ' ; ')"
}

# 例：若起瓶盖声在 0.21s 才发声，从 0.19s 起切转为 0 延迟 WAV
ffmpeg -y -ss 0.19 -i fs_open_cap.mp3 -t 1.6 prep\sfx_pop.wav
```

---

## 3. 商业配乐高能副歌段定位与裁切

不要盲目从 `0.0s` 使用 30 秒配乐（前奏往往偏弱），先按 2 秒窗口扫描全曲响度，选取能量最强的 10 秒区间：

```powershell
for ($t = 0; $t -le 18; $t += 2) {
  $m = (ffmpeg -ss $t -t 2 -i music.mp3 -af volumedetect -f null NUL 2>&1 | Select-String "mean_volume").ToString().Trim()
  Write-Output "t=${t}s..$($t+2)s : $m"
}

# 裁切最高能 10 秒段并做极顺滑首尾淡变
ffmpeg -y -ss 13.5 -t 10.0 -i music.mp3 `
  -af "afade=t=in:st=0:d=0.08,afade=t=out:st=9.45:d=0.55" prep\music_10s.wav
```

---

## 4. 三轨混音建议电平与母带限幅

- **商业配乐轨（`music_10s.wav`）**：`volume={0.55}`（稳托节奏，不淹没物理细节）
- **视频模型原生音轨（`<OffthreadVideo volume={...}>`）**：`volume={0.85}` – `0.92`（让真实流体/碰撞原声自然呼吸）
- **Freesound 实录音效轨（`<Audio volume={...}>`）**：
  - 标志性动作瞬态（起瓶盖/冰块落杯）：`0.88–0.95`
  - 转场 Whoosh 与 Sub-Drop 重拍：`0.72–0.85`
  - 持续气声/倾倒底噪：`0.45–0.55`

Remotion 渲染出成片后，做一次**画面零损（`-c:v copy`）广播级真峰值限幅**，防止多轨叠加在重拍瞬间产生 `0.0 dB` 削波破音：

```powershell
ffmpeg -y -i out\promo.mp4 -c:v copy `
  -af "volume=-1.5dB,alimiter=limit=0.89:attack=3:release=45" `
  -c:a aac -b:a 192k out\promo-master.mp4
```
