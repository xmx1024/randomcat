# Random Cat

A random cat GIF, at its native size, on every load. nginx, static files, and one small Python script for captions. No database.

Embed it anywhere and get a different cat each time:

    <img src="https://cat.systm32.xyz/cat.gif">

For a forum signature, put the size in the URL and you get a cat that fits inside it:

    [img]https://cat.systm32.xyz/500x100.gif[/img]

Add a file size limit if the forum has one: `/500x100-200k.gif` stays under 200 KB. Without one, embeds stay under 1.5 MB.

Add text with `_` for spaces (and `__` for a real underscore). One piece goes at the bottom, two go top and bottom:

    https://cat.systm32.xyz/500x100/so_fluffy.gif
    https://cat.systm32.xyz/cat/monday/no_thanks.gif
    https://cat.systm32.xyz/cat.gif?top=monday&bottom=no+thanks

If a site refuses GIFs, ask for `.png` instead: `/cat.png` or `/500x100.png`. It is still sent as an animated GIF.
`/cat?.png` works too.

## How it works

- `build.py` makes smaller copies of every GIF ahead of time.
- `/cat.gif`, `/500x100.gif` and `/500x100-200k.gif`: `cats.js`, run inside nginx, finds each cat's largest copy that meets
  the limits, then picks a cat at random. Caching is turned off, and nothing is ever enlarged.
- Captions: nginx asks `caption/caption.py` (Pillow, ffmpeg, gifsicle) to draw the text on the chosen cat, and caches the result. If that
  fails or is too busy, you get the cat without text. `caption/words.py` does the same for web addresses and anything in
  `caption/blocked.txt`, one word or phrase per line (not included here).
- `/`: `public/index.html` shuffles the list in `cats.json`, so you see every cat once before any repeats.
- `/?g=name.gif` opens the page on one cat; `/gifs/name.gif` is the original file, full size.

## Add cats

1. Copy `.gif` files into `gifs/`, named with letters, numbers and hyphens.
2. Add the author, license and source to `credits.json` (optional for your own GIFs).
3. Run `./deploy.sh`, or run `python3 build.py` and copy over the files listed in `deploy.sh` yourself.

`deploy.sh` uses rsync, so it only sends what changed. It reads two commands from an untracked `.deploy.env`: `RSYNC_RSH`, the remote
shell for rsync, and `RUN`, which runs its argument as root on the server. nginx needs njs (`libnginx-mod-http-js`), `build.py` needs `gifsicle`,
and captions need `ffmpeg gifsicle python3-pil fonts-dejavu-core` on the server.

## Image credits

The GIFs belong to their authors and keep their own licenses, listed in [`credits.json`](credits.json).
The caption font is Anton, under the [Open Font License](caption/OFL.txt).
Many are short clips cut from longer videos, and the site also serves resized copies.
