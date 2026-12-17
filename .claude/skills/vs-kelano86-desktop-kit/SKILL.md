---
name: vs-kelano86-desktop-kit
description: Show apps being used in a video without a screen recording. A Mac desktop rebuilt in Remotion (Finder, Google Chrome with a real page capture, Notion, the Claude app, Claude Code in Terminal, Blender, DaVinci Resolve) with the Dock, the menu bar, windows that open out of their icons, a pointer that moves like a hand, typing that types like a person, and a camera that frames any detail in 16:9 or 9:16, sharp at 4K. Use when someone wants a screen moment for a video ("show me typing this prompt into Claude Code", "the site loading in Chrome", "a fake desktop", "rebuild my screen", "screen recording without recording"), an app demo animation, or a desktop scene in Remotion, even if they don't name the kit.
---
# Desktop kit

A screen recording is stuck at the size and speed it was filmed. This kit draws the screen instead:
every window, menu and line of text is rebuilt in code, so the camera can push into a single word
at 4K and stay sharp, the pointer lands exactly where it should, and typing never has a typo you
didn't plan. You write the scene as a list of beats; the kit plays it.

- `kit/` is the Remotion project. Copy it, never build inside this folder.
- `kit/src/desktop/demo/Demo.tsx` is the worked example: a 36-second session across every app. Every
  new scene starts as a copy of it.
- `references/parts.md` lists every part and app with the props that move it. Read it before
  writing a scene.

## Before you start

Needs Node 22 or later (the page capture uses Node's built-in WebSocket), Google Chrome for page
captures, and about 1 GB of disk for the packages. Remotion fetches its own headless browser on
the first render.

## The steps

### 1. Agree the moment

Unless the user has already said, ask:
- what happens on screen, beat by beat, and in which apps;
- how long it runs, and what voiceover it sits under, if any (beats should land on words);
- which formats: 16:9, 9:16 or both.

Write it back as a short beat list with rough times (`0:00 Chrome opens from the Dock`,
`0:02 types localhost:3000`, ...) and get a yes before building. Everything on screen (prompts,
replies, file names, page content) should come from the user's real work. Don't invent a result
they'd show as real, like a benchmark score or a client's name.

### 2. Set up a working copy

Copy `kit/` into the user's project, leaving out `node_modules` and `out`, for example into
`screens/`. If the project already has a copy, reuse it.

```bash
# macOS / Linux
rsync -a --exclude node_modules --exclude out "<this skill>/kit/" screens/
```
```powershell
# Windows
robocopy "<this skill>\kit" screens /E /XD node_modules out
```

Then, in that folder, run `npm install` and `npm run typecheck`. Both must pass before you go on.

### 3. Gather the real material

The kit is only as convincing as what's inside its windows.

- **Websites:** capture each page the scene shows.
  ```
  node scripts/capture.mjs https://example.com public/desktop/pages/example.jpg --scale=4 --tiles --settle=1500
  ```
  That's for a 4K video; for 1080p, `--scale=2` without `--tiles` is enough. The script prints the
  page's CSS width: pass it as `page.width`. Look at the capture before you use it. Pinned (sticky)
  scroll sections come out blank, so stop above them with `--max=<px>`. A local file works too:
  `file:///C:/path/page.html`.
- **Footage and renders** for Finder thumbnails, Blender's viewport and Resolve's clips go in
  `public/desktop/media/`, about 3200 px wide for a 4K video. To pull a frame from the user's video:
  `ffmpeg -ss 5 -i clip.mp4 -frames:v 1 -q:v 2 public/desktop/media/clip0.jpg`.
- **Icons:** the kit ships plain stand-ins. The real ones make it read as a real Mac; see "Icons"
  below.

### 4. Write the scene

Copy `src/desktop/demo/Demo.tsx` to `src/desktop/scenes/<Name>.tsx`. The imports stay the same.
Keep its layout:

1. **Where things are:** window rects on the virtual screen, which is 1920 x 1080 units at any
   output size.
2. **When things happen:** one constants block `T`. Derive later beats from earlier ones, and get
   typing lengths from `typeFrames(text, opts)` so a submit lands when the typing ends.
3. **The pointer:** cursor keys, plus a `ClickRing` on each click.
4. **The camera:** one key list per format.
5. **The scene:** the JSX.

Register it in `src/desktop/entry.tsx` as two compositions: `<Name>-16x9` at 1920 x 1080 and
`<Name>-9x16` at 1080 x 1920, both at 30 fps.

Follow these rules, which make it read as a real person at a real Mac:
- Everything runs on absolute frames, with no Sequences.
- The pointer travels to whatever gets clicked and arrives before the click.
- A window opens out of its Dock icon (`open: { at, from: dockIcon(id) }`). The Dock's bounce,
  running dot and name label sit on the same frames.
- The app in front names the menu bar (`app`), and only its window is `active`.
- One camera move per beat, held long enough to read: about a second for every three words of text
  on screen.
- 16:9 frames windows (`w` 800 to 1920 units).
- 9:16 can't show a whole window and still fill the height. It follows the detail instead, with a
  crop at most about 600 units wide (the demo's `P()` helper keeps it on the screen). If a window
  must read whole in 9:16, give it a narrower rect for that format, as the demo does for Claude.
- Keep tilts small, 2 to 8 degrees. Use no blur and no depth of field: a rebuilt screen reads best
  sharp edge to edge.

### 5. Check it

Bundle once, then render a still at every beat in both formats:

```
npx remotion bundle src/desktop/entry.tsx --out-dir out/bundle
npx remotion still out/bundle <Name>-16x9 out/check/16x9-090.png --frame=90
```

Look at every still. Check that:
- the text is readable at the size it plays;
- nothing important is cut off at the crop's edge;
- the pointer is on its target;
- the app matches today's app. Compare with the live app or a current screenshot: apps change
  their layouts, and the kit was drawn in December 2026.

Fix what you find and check again. Then watch the motion in the Studio with `npm run studio`.

The `DesktopProbe` composition shows one app at a time, for checking a look:
`--props='{"wallpaper":"ember","scene":"notion"}'`. Its scenes are code, chat, notion, finder,
blender, resolve and chrome.

### 6. Render

```
npx remotion render src/desktop/entry.tsx <Name>-16x9 out/<name>-16x9-4k.mp4 --scale=2 --crf=16
npx remotion render src/desktop/entry.tsx <Name>-9x16 out/<name>-9x16.mp4
```

`--scale=2` renders the 1920 x 1080 composition at 3840 x 2160. The interface redraws sharp at any
size, and `--crf=16` keeps the encode clean. Watch the render once through before handing it over.

## Icons

Put the files in `kit/public/desktop/icons/` (in the working copy), named by app id: `finder`,
`chrome`, `notion`, `claude`, `terminal`, `blender`, `resolve`, plus `apple` for the menu bar's mark.
Each icon can come in one of two forms:

- **`<id>.png`, the whole macOS icon.** On a Mac, convert it from the app:
  ```bash
  defaults read "/Applications/Google Chrome.app/Contents/Info" CFBundleIconFile   # -> app (add .icns)
  sips -s format png -Z 512 "/Applications/Google Chrome.app/Contents/Resources/app.icns" --out public/desktop/icons/chrome.png
  ```
  Some apps keep their icon only in `Assets.car`, with no `.icns`. For those, use the logo route.
- **`<id>-logo.png` or `.svg`, a bare logo,** from the company's brand or press page. The kit sets it
  on a light tile the way macOS does.

Bundle again after adding files: the bundle reads `public/` when it's made. App names and logos are
their owners' trademarks. Showing the apps a video is about is normal; don't make a video look
endorsed by them.

## Adding an app

1. Add it to `APPS` in `icons.tsx` (a name and an icon).
2. Add its menus to `MENUS` in `MenuBar.tsx`.
3. Build its window in `apps/` on top of `Window`. `Finder.tsx` is the simplest one to copy.

Draw it from a current screenshot of the real app, and check it with a probe still.

## Traps

- The interface redraws at any size, but the pictures inside the apps can't. For 4K, give them the
  pixels: page captures at `--scale=4`, media about 3200 px wide.
- At `--scale=4`, a whole-page capture drops the page's animated layers. `--tiles` shoots one screen
  at a time and stitches them, so use it.
- `--tiles` hides the page's fixed elements after the first screen, so a fixed nav doesn't repeat
  at every join. If something still repeats, it's a fixed layer the script missed: look at the
  joins in every capture.
- Add a file to `public/` and the scene won't see it until you bundle again.
- Inter stands in for SF Pro and Cascadia Mono for SF Mono, because Apple's fonts can't be shipped.
  Don't copy SF fonts from the user's Mac into anything they'll share.
