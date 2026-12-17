# Your app icons

Empty on purpose: the kit ships no logos and draws a plain stand-in for each app. Put the real
icons here, named by app id, and they take over. Bundle again afterwards.

| File | What it is |
|---|---|
| `<id>.png` | The app's whole macOS icon, its shape and margin included. On a Mac: `sips -s format png -Z 512 "/Applications/<App>.app/Contents/Resources/<icon>.icns" --out <id>.png` |
| `<id>-logo.png` or `<id>-logo.svg` | A bare logo, from the company's brand page. It's set on a light tile. |
| `apple.svg` or `apple.png` | The mark at the left of the menu bar. |

The app ids are `finder`, `chrome`, `notion`, `claude`, `terminal`, `blender` and `resolve`.
