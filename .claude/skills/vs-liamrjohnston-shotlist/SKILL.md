---
name: vs-liamrjohnston-shotlist
description: Pick, configure and render one of 34 cinematic 9:16 motion-graphic shots (Remotion, 1080x1920, 30 fps) with your own logos, clips and screenshots, or make a spin-off of a shot. Use when a vertical video beat needs a screen, logo, footage, AI-output or app moment.
---
# Shotlist

34 ready shots, each one file in `src/shots/<Name>.tsx`, registered as a Remotion composition with demo defaults. Every shot takes typed props for its logos, clips, screenshots and text.

## The shots

| Shot | Family | What it does | Use it for | Needs |
|---|---|---|---|---|
| Inside the Screen (`InsideTheScreen`) | Screens | Just an AI chat prompt box, close up. The prompt types on one line while the camera slides along with the cursor to the send button; after send the answer lands above the box with the key number highlighted. | A result or number an assistant gave you. | Prompt text, answer text |
| Inside the Screen, angled (`InsideTheScreenAngled`) | Screens | Same as Inside the Screen, but the box enters turned about 30 degrees from the side and eases to straight-on as the cursor reaches send. | Same, with more depth on the way in. | Prompt text, answer text |
| Inside the Screen B (`InsideTheScreenB`) | Screens | One-line typing on just the prompt box, then the full chat window opens around it and the answer lands. | When the whole chat should show. | Prompt text, answer text |
| Inside the Screen B, angled (`InsideTheScreenBAngled`) | Screens | Inside the Screen B with the side-angle entry, straight-on by the send. | Same, with depth. | Prompt text, answer text |
| Phone Turn (`PhoneTurn`) | Screens | A phone starts slightly turned with a sliver of screen showing, turns smoothly to face the camera, settles, then the page scrolls. | A website or app on mobile. | A mobile page capture |
| Exploded View (`ExplodedView`) | Screens | Every part of a page lifts off in depth (nav, headline, text, email box, button, photo), the camera glides round, the parts settle back and it ends on the clean full page. | How something is built. | A page capture cut into parts |
| Fragment Snap (`FragmentSnap`) | Screens | Starts on one detail (a button) and grows out to the full site with its background. | Building from one detail to the whole. | A page capture |
| Logo Wall (`LogoWall`) | Logos | Tight on one logo, then the camera pulls back to reveal it in a wall of logos. | Picking one tool out of many. | A set of logos, one to focus |
| Brand Meet (`BrandMeet`) | Logos | Two glass tiles fly in tilted and fuse into one joined lockup with a label under it. | A partnership or collaboration hook. | Two logos |
| Logo Orbit (`LogoOrbit`) | Logos | Two logos come from far back in depth and land big and centred in joined glass squares, names underneath. | Naming the two tools being connected. | Two logos |
| Giant Logo Behind (`GiantLogoBehind`) | Logos | A logo and its name rise from behind the presenter and settle centred above the presenter panel. | The moment a brand or tool is named. | A logo, optional presenter matte |
| Giant Logo Behind, full (`GiantLogoBehindFull`) | Logos | A giant logo behind the presenter on a full-screen shot, the name above it, never overlapping. | Same, on a full-screen beat. | A logo, optional presenter and matte |
| Film Strip (`FilmStrip`) | Footage | Clips on one angled strip sliding across; the centre one plays. | Several clips or results. | 3 or more clips |
| Clip Wall Dive (`ClipWallDive`) | Footage | A wall of playing clips; the camera picks one and dives into it until it fills the screen. | From lots of examples to one. | 6 or more clips |
| Panel Portal (`PanelPortal`) | Footage | A clip plays in a second window framed like the presenter panel, then the camera pushes through it to full screen. | From talking to full-screen footage. | One clip |
| Versus Split (`VersusSplit`) | AI outputs | Old on top, new underneath, both playing, a hook band across the middle that changes once. | Comparing two versions or tools. | Two clips, two labels, a true claim |
| Wipe Compare (`WipeCompare`) | AI outputs | One frame; a divider slides across old versus new, then wipes fully to the new one with a rank tag. | Before and after, old and new. | Two clips |
| Prompt to Render (`PromptToRender`) | AI outputs | A generation tool's prompt box: the prompt types on one line with a slide-across camera, Generate, then the video develops in place and fills the screen. | From the prompt to the result. | Prompt text, one output clip |
| Card Stack Flick (`CardStackFlick`) | AI outputs | Tall output cards in a tilted stack; each flicks away on a beat and the next plays; ends on the one that matters. | Testing many hooks or ads. | 5 or more clips |
| Stills to Motion (`StillsToMotion`) | AI outputs | A wall of stills; the camera dives into one, it comes alive and fills the screen. | Consistency, references, one picked from many. | Stills and the matching clip |
| Arena Climb (`ArenaClimb`) | AI outputs | A leaderboard; one entry climbs to number 1, its row opens into its video and the name retypes. | A ranking moment. | Leaderboard rows and scores, one clip |
| Output Grid (`OutputGrid`) | AI outputs | One prompt in a tool's box, Generate, then 4 and then 9 outputs land in rhythm. | One prompt, many results. | 9 clips |
| Shutter Flash (`ShutterFlash`) | AI outputs | Full-screen clips swap fast on the beat with a quick shutter blink between them; lands on the hero clip with a hook. | Lots of outputs fast; the energy beat. | 5 or more clips |
| Logo Constellation (`LogoConstellation`) | AI outputs | A logo in the middle; clips keep branching off it on squiggly dotted lines while the camera tilts and glides, until the screen is full; a number lands. | Many tests or outputs from one tool. | A logo, 8 or more clips |
| Format Triptych (`FormatTriptych`) | AI outputs | Each format swings to the middle big and plays long enough to see, then all three fan out under a closing line. | The kinds of output a tool makes. | One clip per format |
| Clip Ring (`ClipRing`) | AI outputs | The presenter stays in a framed panel while a curved wall of playing clips turns behind and above, under a two-line title. | Naming a model or company with its outputs around it. | 6 or more clips, title lines |
| Timeline Scrub (`TimelineScrub`) | AI outputs | A tilted 3D timeline under a big preview; the playhead glides and each clip lifts off the track into the preview with its name above. | Walking through several outputs in order. | 3 or more clips |
| Connection Map (`ConnectionMap`) | Apps and tools | Connected tools in one row across the full width with names above their tiles and a central tool low in the middle; dotted lines draw on; pulses go out on the job and come back on the result. | How tools connect. | A centre logo and three tool logos |
| Hand Off (`HandOff`) | Apps and tools | In a desktop assistant app, the assistant hands the job to another tool (tool row ticking), then the result bursts forward big. | One tool handing work to another. | App text, the output clip |
| Model Shelf (`ModelShelf`) | Apps and tools | The model chip in the prompt box opens; the current models rise, then the new ones slide in as big glass rows with marks. | New models or options you get. | Model names and marks |
| Cost Drop (`CostDrop`) | Apps and tools | A bill counts up at a price with whole digits only, settles, then counts down to zero extra on your plan; then the full plan card and the camera moves in on what is included. | Money saved. | A price, a plan card image |
| Usage Bar A (`UsageBarA`) | Apps and tools | The camera rides along a usage bar in 3D as it fills to the limit, then the overflow spills into a second plan's bar underneath. | Plans, limits, usage. | Percentages, plan names |
| Usage Bar B (`UsageBarB`) | Apps and tools | A giant percentage counts up to the limit, then a second plan takes over and counts up from 0 while the first stays parked. | The same, when the number is the point. | Percentages, plan names |
| Result Stack (`ResultStack`) | Apps and tools | The whole app window first: the chat hands the job off, the results come back in the chat, rise into a grid and land with a closing line. | Showing the outputs people want, inside the app. | App text, four outputs |

## Pick a shot per beat

1. Say what the beat is: a result to show, a name to land, many examples, a comparison, a ranking, an app moment.
2. Match it to the "Use it for" column. Check the "Needs" column: only pick a shot when you have the inputs (real logos, real clips, fresh screenshots).
3. Never use the same shot twice in a row. Alternate families.
4. If a shot sits above a presenter panel, either pass `presenter` (a video) or leave it out and the area shows only the background.

## Render

```
npm install
npx remotion studio src/index.ts
npx remotion render src/index.ts LogoOrbit out/LogoOrbit.mp4 --props='{"logos":[{"src":"demo/logos/acme.svg","name":"Acme"},{"src":"demo/logos/nova.svg","name":"Nova"}]}'
```

Asset props are paths inside `public/` (the Remotion public folder; the demo assets are in `public/demo/`), full URLs or data URIs. Put your own files in `public/`. Fonts (Clash Display, Satoshi) load from Fontshare at render time; offline, a system fallback is used.

## Make a spin-off of a shot

1. Copy `src/shots/<Name>.tsx` to a new file with a new name and change the `id` in its `<Name>Shot` entry.
2. Add the import and entry in `src/shots/registry.ts` and a line in `src/shots/index.ts` (the check script needs every shot file listed in both).
3. Change props first; change motion or layout only if that is the point. Keep the camera, easing, glass and timing maths otherwise.
4. Check it against the quality rules below, render stills at the start, middle and end, and look at them.

## Quality and format rules

- 1080x1920, 30 fps.
- Typing in a prompt box runs on one line, with the camera sliding along to the send button.
- Show the whole graphic before moving in on it.
- Readable holds are at least 0.8 seconds.
- Use real logos and real UI from fresh screenshots.
- Rolling numbers show whole digits, never sliced.
- The same shot never plays twice in a row.
- Nothing fades or gets cut off at the bottom.
