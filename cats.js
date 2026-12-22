// Runs inside nginx (njs). Picks a random cat, as the largest copy of it that meets the limits:
//   /cat.gif             any size
//   /500x100.gif         fits in 500 by 100
//   /500x100-200k.gif    ... and is at most 200 KB
import sizes from 'sizes.js'; // per cat: [width, height, bytes, path], largest first

const MAX_KB = 1500; // unless the URL asks for another limit

function serve(r) {
    const m = r.uri.match(/^\/(\d+)x(\d+)(?:-(\d+)k)?/);
    const w = m ? +m[1] : Infinity, h = m ? +m[2] : Infinity;
    const bytes = (m && m[3] ? +m[3] : MAX_KB) * 1024;
    let fits = sizes
        .map(copies => copies.find(c => c[0] <= w && c[1] <= h && c[2] <= bytes))
        .filter(c => c);
    if (m && m[3]) {
        // A tight byte limit leaves some cats tiny. Prefer the ones that still fill the box well.
        const fill = c => Math.max(c[0] / w, c[1] / h);
        const best = Math.max.apply(null, fits.map(fill));
        fits = fits.filter(c => fill(c) >= best * 0.6);
    }
    if (!fits.length) {
        r.headersOut['Content-Type'] = 'text/plain';
        r.return(404, 'No cat is that small.\n');
        return;
    }
    r.internalRedirect('/pick/' + fits[Math.floor(Math.random() * fits.length)][3]);
}

export default { serve };
