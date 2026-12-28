# 7m-anniv — 3D ASCII Christmas Story

A 4-scene interactive **3D ASCII Christmas storytelling** web experience built with pure HTML5 Canvas & JavaScript, paired with *Last Christmas* background music — created as a 7-month anniversary gift for **Milk** from **Tew**. ♥

## Live Demo

Hosted via GitHub Pages:  
https://ezekielmorales.github.io/7m-anniv/

## The Story (4 Scenes)

1. **I. The Christmas Tree** — A dense 3D ASCII pine tree grows upward from the snow with a glowing snow-wave reveal, gold spiral tinsel garland, ornaments, twinkling lights, a golden topper star, and wrapped gifts.
2. **II. Snowman Family** — Five 3D ASCII snowmen of different sizes (big, medium, small, and tiny) build themselves up from the ground in a playful cascade.
3. **III. Santa Is On His Way** — Santa's sleigh overflowing with colorful gifts, pulled by a 5-reindeer team led by red-nosed Rudolph, soaring past a crescent moon and sparkling stardust.
4. **IV. Anniversary Letter** — A typewriter-revealed 7-month anniversary letter framed by dense 3D ASCII friends (Santa, Elf, Snowman, and Rudolph) gently floating around the card.

## Controls

| Action | Control |
| --- | --- |
| Start with music | Click **`▶ Open With Music`** |
| Next scene | Click canvas or **`→`** |
| Previous scene | **`←`** |
| Jump to any scene | Click the 4 dots at the bottom |
| Pause / Resume | **`Space`** |
| Replay from Scene 1 | **`R`** or **`↻ Watch Again`** |
| Toggle music | Click **`♪`** in the bottom-right corner |

## Files

- `index.html` — Complete self-contained 4-scene 3D ASCII storytelling web app.
- `last-christmas.mp3` — Background audio track (auto-started on the 1-tap intro screen).
- `ag4c.py` — Standalone Python terminal renderer for the 3D ASCII Christmas tree.

## Run Locally

No build step required — just serve the folder with any static HTTP server:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000` in your browser.

To run the standalone Python terminal tree:

```bash
python ag4c.py
```

## Customization

Edit the `CONFIG` object near the top of the `<script>` tag in `index.html` to change:
- `sceneDurations` — Duration (in seconds) of each 3D scene.
- `captions` — Title text shown at the top of each scene.
- `letter.title` and `letter.body` — The anniversary letter heading and message.

## Deployment (GitHub Pages)

1. Push the repository to GitHub on the `main` branch.
2. Go to **Settings → Pages**.
3. Under **Build and deployment**, select **Deploy from a branch**, choose **`main`** and **`/ (root)`**, and click **Save**.
