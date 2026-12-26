# Love Heart for Lina 💗

"I love you, Lina" in 28 languages, forming a rotating pink heart —
with "Angel" by Massive Attack in a Spotify-style player card.

**Live:** https://achraf122hm.github.io/love-heart-lina/

## Files

| File | What it does |
| --- | --- |
| `index.html` | The page (small, loads everything else) |
| `style.css` | Player card, signature, layout |
| `heart.js` | Optimized heart renderer (pre-rendered glowing word sprites, adaptive resolution) |
| `player.js` | Spotify-style player; song streams inside the page from 2:15, loads on first tap |
| `love_heart_lina.py` | Python version (pygame) that renders the 1080×1920 image/video |
| `requirements.txt` | Python dependencies |

## Run the Python version

```bash
pip install -r requirements.txt
python love_heart_lina.py          # saves output/love_heart_lina.png
python love_heart_lina.py --show   # opens a window
```

by your ACHRAF · made with love ♡
