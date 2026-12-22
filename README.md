# Random Cat

A random cat GIF, at its native size, on every load. Just nginx and one HTML page: no backend, no database.

Embed it anywhere and get a different cat each time:

    <img src="https://cat.systm32.xyz/cat.gif">

## How it works

- `/cat.gif`: nginx's `random_index` module picks a file from `gifs/` and sends it untouched, with caching turned off.
- `/`: `public/index.html` shuffles the list in `cats.json`, so you see every cat once before any repeats.
- `/?g=name.gif` links to one cat; `/gifs/name.gif` is the file itself.

## Add cats

1. Copy `.gif` files into `gifs/`. Keep anything that isn't a GIF out of that folder, because nginx would serve it as a cat.
2. Add the author, license and source to `credits.json` (optional for your own GIFs).
3. Run `./deploy.sh`, or run `python3 build.py` and copy `public/`, `gifs/` and `nginx.conf` over yourself.

`deploy.sh` reads `DEPLOY_CMD` from an untracked `.deploy.env`: a command that takes a shell script as its argument and
runs it as root on the server, passing stdin through. nginx needs `random_index` (included in Debian's package).

## Image credits

The GIFs belong to their authors and keep their own licenses, listed in [`credits.json`](credits.json).
