# The parts and the apps

Everything lives in `kit/src/desktop/`. Positions are in screen units: the virtual screen is
1920 x 1080 whatever the output size, and later children sit on top. Times are absolute frames at
30 fps.

## The scene's skeleton

```tsx
<Camera keys={portrait ? PORT : LAND}>
  <Desktop wallpaper="ember" app={frontAt(f)} dock={{ running, bounce, label, press }} cursor={CURSOR} overlays={...}>
    <Finder rect={...} />
    <Chrome rect={...} open={{ at, from: dockIcon('chrome') }} ... />
    ...
  </Desktop>
</Camera>
```

`dockIcon(id)` gives an icon's rect and centre (`cx`, `cy`), for the pointer and for `open.from`.

## The parts

| File | What it does |
|---|---|
| `Desktop.tsx` | Draws the wallpaper, windows, overlays, menu bar, Dock and pointer, back to front. `app` names the menu bar; `time` sets its clock. |
| `Wallpaper.tsx` | Silk-band wallpapers drawn in SVG, sharp at any zoom: `ember` (the default), `midnight`, `signal`, `dune`, `graphite`. Add a palette to `WALLPAPERS` for your own colours. |
| `Dock.tsx` | The macOS Dock, Finder first and Trash last. `items` (default `DEFAULT_DOCK`, `'\|'` is the divider), `running` (dots, `true` or from a frame), `bounce` (a launch, from a frame), `bounces`, `label` (the name tooltip while hovering, `[from, to]`), `press`. |
| `MenuBar.tsx` | The Apple menu, the front app's menus (`MENUS`), status icons and the time. |
| `Window.tsx` | A rounded window with the dark-mode hairline, a shadow and traffic lights. `open {at, from}` grows it out of the Dock over 16 frames with a settle; `close {at, to}` sends it back. |
| `Cursor.tsx` | Keys `{f, x, y, click?, kind?}`. The pointer arrives at `f`, travelling on a slight arc; for a click it arrives 5 frames early and hesitates. `kind: 'text'` is the I-beam. |
| `Camera.tsx` | Keys `{f, x, y, w, h?, fit?, tiltX?, tiltY?, ease?}`: the screen area to frame. Zooms move on a log scale, so a push-in feels even. Tilt lays the screen back in 3D. A slow drift keeps a held frame alive (`drift={false}` stops it). |
| `overlays.tsx` | `Highlight` (a marker sweep over a rect), `Spotlight` (dims everything but a rect) and `ClickRing`. |
| `typing.ts` | `typed()` types like a person, with seeded jitter, a beat after each word and the odd burst, at 15 characters a second by default. `typeFrames()` says how long a text takes. `streamed()` streams an AI reply word by word, and `caretOn()` blinks the caret. |
| `time.ts` | `track()` (keyframes), `prog()` (eased progress between two frames), `settle()` (a damped spring with a 4% overshoot) and `rng()`. |
| `icons.tsx` | `APPS` (each app's name and Dock icon), `AppIcon`, `AppMark` (an app's bare mark, for its own header), `Glyph` (small toolbar icons) and `iconFile()` (finds your own icons in `public/desktop/icons/`). |
| `theme.ts` | `SCREEN`, the macOS dark-mode colours (`MAC`), the fonts (`SANS`, `MONO`) and `asset()` for files in `public/desktop/`. |

## The apps (`apps/`)

Every app takes `rect`, `active` (dims the traffic lights when another app is in front), `open` and
`close`.

| App | The props that move it |
|---|---|
| `Finder` | `folder`, `items` (folders, and videos and images with `thumb` pictures), `select: [[frame, index]]`. |
| `Chrome` | `tabs`, `url`; `typeUrl {at}` types the URL into the omnibox and `go` is Return (spinner, progress bar, then the page fades in). `page {src, width, scroll}` is a captured page that scrolls on keys in page pixels; `pageToScreen()` aims highlights and the pointer at a point on it. `profile` is the letter on the profile button. Without `page`, children fill the page area. |
| `ClaudeCode` | `dir`; `prompts [{text, at, submit}]` type into the input box and move up into the transcript; `entries`: `say` (streams), `tool` (runs until `doneAt`, with result lines), `todos` (tick at `doneAt`), `think` (spinner and token count until `until`). Wrapping is computed from the window's real column count. |
| `ClaudeChat` | `compose {text, at, send}` types and sends; `messages` (user bubbles, and assistant replies that stream after a thinking spark, with light markdown). An empty chat shows the greeting with the composer centred; the first message sends it to the bottom. `user`, `model`, `plan`, `recents`; `sidebar={false}` for a narrow window. Optional: `compose.attach` (a file on the prompt), `tools` and `enabled` (the connectors menu), and replies built from `blocks` (text, tool rows, a grid of pictures or clips). |
| `Notion` | `workspace`, `path`, `pages` (the sidebar), `title`, `blocks`: `props`, `h1` to `h3` and `text` (can type in), `todo` (ticks at `doneAt`), `bullet`, `callout`, `divider`. `Tag` makes select pills. |
| `Blender` | `file`, `viewport` (a real render, drifting as if orbiting), `playhead` keys (frame numbers), `objects`, `selected`. |
| `Resolve` | `project`, `clips` (on V1, V2, A1 and A2, in seconds), `pool`, `playhead` keys (seconds). The viewer shows the clip under the playhead, and the media pool rings it. |

## 16:9 and 9:16

One scene, two key lists.
- **16:9** frames whole windows (`w` 800 to 1920).
- **9:16** can't show a whole window and still fill the height: a crop at most about 600 units wide
  does. `P(f, cx, cy, w)` in the demo centres a crop on a point and keeps it on the screen. So in
  9:16 the camera follows the detail: the omnibox, the prompt, the to-do that ticks, the playhead.
  Where a whole window has to read in 9:16, give it a narrower rect for that format, as the demo
  does for Claude.

## Assets (`public/desktop/`)

| Folder | What's in it |
|---|---|
| `fonts/` | Inter (standing in for SF Pro) and Cascadia Mono (for SF Mono), both under the SIL Open Font License; the licence texts are alongside. |
| `media/` | Stand-in pictures for Finder, Blender and Resolve: renders of an original 3D coupe, about 3160 x 1780. Swap in the video's own footage and renders. |
| `pages/` | Page captures for Chrome. `demo.jpg` is the made-up site in `kit/demo-page/`. |
| `icons/` | Empty. Put the real app icons here (see SKILL.md, "Icons"). |
