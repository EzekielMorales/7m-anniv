# README_AI — Guide for AI Agents

This document helps future AI coding agents understand, modify, and verify `7m-anniv` safely and quickly.

## Repository Structure

| File | Role |
| --- | --- |
| `index.html` | Single-file, self-contained 4-scene 3D ASCII storytelling web app (HTML + CSS + inline JS). |
| `last-christmas.mp3` | Background audio track loaded by `<audio id="bgm" src="last-christmas.mp3" loop autoplay preload="auto">`. |
| `ag4c.py` | Standalone Python (`numpy`) terminal renderer for the 3D ASCII Christmas tree. |
| `README.md` | User-facing English documentation. |
| `CONTEXT.md` | Product context, design decisions, and history. |
| `.gitignore` | Ignores `__pycache__/`, `*.pyc`, `.DS_Store`. |

## Architecture Inside `index.html`

1. **CSS & DOM**
   - `#ascii` — Full-viewport `<canvas>` drawing every 3D scene and background stars/snow.
   - `#veil` — Crossfade transition overlay between scenes.
   - `#caption` — Subtle top-center scene title.
   - `#intro` / `#startBtn` — Minimal 1-tap opening screen to unlock audio in sync with `t=0`.
   - `#letterWrap` / `.letter-frame` / `.letter-card` — Scene 4 romantic letter overlay (scrollbar hidden).
   - `.dots` — Scene navigation dots (`0..3`).
   - `#audioBtn` / `#soundHint` — Music toggle and blocked-autoplay hint pill.

2. **JavaScript Sections**
   - `CONFIG` — Top-level editable settings: `fps`, `sceneDurations` (`[13.5, 11.5, 10.0]`), `captions`, and `letter` (`title`, `body`).
   - **Geometry helpers:** `makeRng`, `randn`, `envelope`, `fib`, `addSphere`, `addCylinder`, `addBox`, `addGround`.
   - **Scene builders:**
     - `buildTreeScene()` → Scene `0`
     - `addSnowman(...)` + `buildSnowmanScene()` → Scene `1` (uses `t0` for progressive bottom-up snow-wave reveal)
     - `addReindeer(...)` + `addGiftBox(...)` + `buildSantaScene()` → Scene `2`
     - `addMiniSanta(...)` + `addMiniElf(...)` + `buildLetterFriendsScene()` → Scene `3` (frames the letter card on canvas)
   - **Renderer:** `render(sIdx, t, gt)` uses a typed `Float32Array` z-buffer, Lambertian shading (`ldx, ldy, ldz`), per-material ASCII ramps (`NEEDLE`, `BALL`, `LIGHT`, `GARLAND`, `SNOWCAP`, `GROUND`, `STAR`, `GLOW`, `SOLID`).
   - **Story state & transitions:** `goToScene(idx)`, `renderLetterTypewriter(dt)`, keyboard/click handlers, and `window.__goToScene(i, t)` test helper.
   - **Audio controller:** Attempts `bgm.play()` on load; on rejection, waits for `#intro`/`#startBtn` click to start story + audio together.

## Verification

Before committing edits to `index.html`, always validate inline JavaScript syntax:

```powershell
python -c "import re, subprocess, tempfile, os; html=open('index.html',encoding='utf-8').read(); m=re.search(r'<script>(.*)</script>',html,re.S); p=os.path.join(tempfile.gettempdir(),'check_story.js'); open(p,'w',encoding='utf-8').write(m.group(1)); r=subprocess.run(['node','--check',p],capture_output=True,text=True); print('NODE CHECK:', r.returncode, r.stderr); raise SystemExit(r.returncode)"
```

To smoke-test `ag4c.py` without entering its infinite terminal loop:

```powershell
python -c "import ag4c, numpy as np; s=ag4c.build(); rng=np.random.default_rng(42); stars=np.column_stack([rng.random(140),rng.random(140),rng.uniform(0.01,0.04,140),rng.uniform(0,6.28,140)]); f,l,d,li=ag4c.render_frame(s,11.47,90,32,stars); print(len(s[0]),l,d,li)"
```

## Guidelines for Future Edits
- Keep `index.html` **static and build-free** for GitHub Pages compatibility.
- Keep all characters in the **dense 3D point-cloud ASCII style** rendered on `#ascii` canvas — do not replace them with thin HTML text-art stick figures.
- Avoid introducing external CDN dependencies, frameworks, or visible scrollbars on `.letter-card`.
- When adjusting Scene 4 character positions, test both wide desktop (`1280px+`) and narrow screens so figures stay cleanly outside `.letter-card`.
- Do not push to `origin` unless the user explicitly asks.
