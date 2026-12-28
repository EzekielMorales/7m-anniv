# Project Context — `7m-anniv`

## Purpose
A personal 7-month anniversary web gift from **Tew** to **Milk**, combining a nostalgic *Christmas* theme with a 3D ASCII visual aesthetic inspired by procedural terminal point-cloud animations.

## Key Decisions & Aesthetic Direction
- **Pure Storytelling (No Code Editor Clutter):** Initially explored a split screen with scrolling Python source code and HUD stats; the user explicitly preferred a clean, full-screen cinematic experience focused purely on the 3D ASCII visuals.
- **Visual Style:** High-density z-buffered **3D point-cloud ASCII** rendered on a single HTML5 `<canvas>` with radial night-sky gradients, falling snow/twinkling stars, directional Lambertian lighting, and smooth character luminance ramps.
- **Cohesive 4-Scene Arc:**
  1. **I. The Christmas Tree (`13.5s`)** — Grows bottom-to-top with a white snow-wave frontier, drooping branch whorls, gold spiral tinsel garland, baubles, 170 twinkling lights, topper star, and 5 wrapped gifts.
  2. **II. Snowman Family (`11.5s`)** — 5 snowmen of varied sizes (big, medium, small, little, tiny) that progressively build up from the ground in a staggered cascade like the tree, accompanied by mini gifts.
  3. **III. Santa Is On His Way (`10.0s`)** — Santa's sleigh overflowing with 9 colorful wrapped gifts, pulled by a 5-reindeer team led by red-nosed Rudolph, soaring past a crescent moon and stardust trail.
  4. **IV. Anniversary Letter** — Dark translucent card (hidden scrollbar) with an English typewriter love letter signed `My dearest love, Milk ♥` / `Forever yours, Tew ♥`, framed by **dense 3D ASCII characters** (Santa, Elf, Snowman, Rudolph) rendered directly on the canvas around the card edges. *(Replaced earlier thin line-art HTML ASCII peekers so all 4 scenes share one cohesive 3D style.)*
- **Audio & Autoplay Policy:** Uses the user-provided `last-christmas.mp3`. Because modern browsers block unmuted autoplay prior to user interaction, the page tries `bgm.play()` first and falls back to a minimal 1-tap `▶ Open With Music` intro overlay so music starts at `t=0.00s` in sync with Scene 1.
- **Deployment Target:** Static GitHub Pages (`https://ezekielmorales.github.io/7m-anniv/`) from branch `main`, folder `/ (root)`.

## Constraints
- Must remain **zero-build / zero-backend** static files so GitHub Pages serves it directly.
- Keep `last-christmas.mp3` at repo root next to `index.html`.
- Preserve responsive scaling on both desktop and mobile viewports.
