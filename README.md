# Random Cat

A random cat GIF, at its native size, on every load. Just nginx and static files: no backend, no database.

Embed it anywhere and get a different cat each time:

    <img src="https://cat.systm32.xyz/cat.gif">

For a forum signature, put the size in the URL and you get a cat that fits inside it:

    [img]https://cat.systm32.xyz/500x100.gif[/img]

If a site refuses GIFs, use the old trick: `/cat?.png` or `/500x100?.png`. It is still an animated GIF.

## How it works

- `/cat.gif`: nginx's `random_index` module picks a file from `gifs/` and sends it untouched, with caching turned off.
- `/500x100.gif` (any size): `build.py` makes smaller copies of every GIF ahead of time. `cats.js`, run inside nginx,
  finds each cat's largest copy that fits, then picks one at random. Nothing is ever enlarged.
- `/`: `public/index.html` shuffles the list in `cats.json`, so you see every cat once before any repeats.
- `/?g=name.gif` links to one cat; `/gifs/name.gif` is the file itself.

## Add cats

1. Copy `.gif` files into `gifs/`, named with letters, numbers and hyphens. Keep anything that isn't a GIF out of that folder, because nginx would serve it as a cat.
2. Add the author, license and source to `credits.json` (optional for your own GIFs).
3. Run `./deploy.sh`, or run `python3 build.py` and copy over the files listed in `deploy.sh` yourself.

`deploy.sh` reads `DEPLOY_CMD` from an untracked `.deploy.env`: a command that takes a shell script as its argument and
runs it as root on the server, passing stdin through. nginx needs `random_index` (included in Debian's
package) and njs (`libnginx-mod-http-js`). `build.py` needs `gifsicle`.

## Image credits

The GIFs belong to their authors and keep their own licenses, listed in [`credits.json`](credits.json).
Many are short clips cut from longer videos, and the site also serves resized copies.
