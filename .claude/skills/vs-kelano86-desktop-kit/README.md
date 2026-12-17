# Desktop Kit

**Show apps being used in your videos without ever screen recording.**

![Four moments from the demo: Chrome loading a site, Claude Code at work, a DaVinci Resolve timeline and the whole rebuilt desktop](docs/demo.jpg)

A Mac desktop rebuilt in code with [Remotion](https://www.remotion.dev). Every window, menu and line
of text is drawn, not filmed. That means:

- the camera can push into a single word at 4K and it stays sharp;
- the pointer lands exactly where you want it;
- the typing never has a typo you didn't plan;
- one scene renders in 16:9 and in 9:16.

It's a Claude Code skill: you describe the moment ("I type a prompt into Claude Code, the site
updates in Chrome, 15 seconds"), and Claude builds the scene and renders it.

**What's in it**

- **Seven apps:** Finder, Google Chrome (with a real capture of any web page), Notion, the Claude
  app, Claude Code in Terminal, Blender and DaVinci Resolve.
- **The desktop:** the Dock with launch bounces and running dots, the menu bar, and windows that
  open out of their icons.
- **A pointer** that moves like a hand: it travels on a curve and hesitates before it clicks.
- **Typing** with a person's rhythm, and AI replies that stream in word by word.
- **A camera** that frames any part of the screen, tilts in 3D, and follows the detail in 9:16.
- **A page capture script** that turns any website into a tall image the Chrome window scrolls
  through.

## Install

In the Claude Code app, paste this into a session:

```
Install this skill: https://github.com/kelano86/desktop-kit
```

Or with git:

```bash
git clone https://github.com/kelano86/desktop-kit ~/.claude/skills/desktop-kit
```
```powershell
git clone https://github.com/kelano86/desktop-kit "$HOME\.claude\skills\desktop-kit"
```

Start a new session, then ask for a scene, for example:

> Use the desktop kit: I open Chrome, type localhost:3000, the site loads, then I ask Claude Code
> to add a pricing section and it runs the build. About 15 seconds, in 16:9 and 9:16.

**Needs:**
- Node 22 or later;
- Google Chrome, for page captures;
- about 1 GB of disk for the packages.

Remotion fetches its own headless browser the first time it renders.

## Run the demo yourself

```bash
cd ~/.claude/skills/desktop-kit/kit    # or wherever you put it
npm install
npm run studio        # opens Remotion Studio: scrub through the demo
npm run demo          # renders the 36 s demo in 16:9 at 4K
npm run demo:9x16     # and in 9:16
```

To make your own scene, let Claude do it with the skill, or copy `kit/src/desktop/demo/Demo.tsx`
and follow `references/parts.md`.

## App icons

The kit ships no logos. Each app has a plain drawn stand-in. Drop the real icons into
`kit/public/desktop/icons/` and they take over:

- `chrome.png`, `notion.png` and so on: the app's whole macOS icon. On a Mac, `sips` converts
  them from the apps (see SKILL.md).
- `chrome-logo.svg` and so on: a bare logo from the company's brand page, set on a tile.
- `apple.svg`: the menu bar's mark.

## Make it yours

- **Wallpapers:** five palettes in `Wallpaper.tsx`; add your own colours.
- **Your work in the windows:** put your own page captures, footage stills and renders in
  `kit/public/desktop/`.
- **More apps:** add an app in three files (see SKILL.md, "Adding an app").

## Licences

- **The code:** MIT (see `LICENSE`).
- **Fonts:** Inter and Cascadia Mono are under the SIL Open Font License. Their licences are in
  `kit/public/desktop/fonts/`. They stand in for Apple's SF fonts, which can't be shipped.
- **Demo content:** the demo website (`kit/demo-page/`) and the coupe renders are original, made
  for this kit.
- **Remotion** has its own licence: it's free for individuals and companies of up to three people,
  and bigger teams need a company licence. See [remotion.dev/license](https://www.remotion.dev/license).

Not affiliated with Apple, Google, Notion, Anthropic, the Blender Foundation or Blackmagic Design.
The app names are their owners' trademarks, and the kit ships none of their logos.
