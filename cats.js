// Runs inside nginx (njs). Picks a random cat, as the largest copy of it that meets the limits:
//   /cat.gif             any size
//   /500x100.gif         fits in 500 by 100
//   /500x100-200k.gif    ... and is at most 200 KB
// Text goes in ?top=...&bottom=..., or in the path, with _ for spaces:
//   /500x100/bottom_text.gif   /cat/top_text/bottom_text.gif
import sizes from 'sizes.js'; // per cat: [width, height, bytes, path], largest first

const MAX_KB = 1500; // unless the URL asks for another limit
const CAPTION_KB = 700; // bigger GIFs are slow to draw on

// 'so_fluffy.gif' -> 'so fluffy', and __ -> _
const words = s => decodeURIComponent(s).replace(/__|_/g, u => u === '_' ? ' ' : '_').trim();

function captions(r) {
    // The raw URL, so that an encoded / inside the text isn't taken for a separator.
    const parts = r.variables.request_uri.split('?')[0].split('/').slice(2);
    if (parts.length) {
        const last = parts.length - 1;
        parts[last] = parts[last].replace(/\.(gif|png)$/i, '');
        const text = parts.map(words);
        return text.length > 1 ? { top: text[0], bottom: text[1] } : { top: '', bottom: text[0] };
    }
    const arg = k => String([].concat(r.args[k] || '')[0]).replace(/\+/g, ' ').trim();
    return { top: arg('top'), bottom: arg('bottom') || arg('text') };
}

function serve(r) {
    let text;
    try {
        text = captions(r);
    } catch (e) {
        r.headersOut['Content-Type'] = 'text/plain';
        r.return(400, 'Bad text.\n');
        return;
    }
    const captioned = text.top || text.bottom;
    const m = r.uri.match(/^\/(\d+)x(\d+)(?:-(\d+)k)?/);
    const w = m ? +m[1] : Infinity, h = m ? +m[2] : Infinity;
    const limit = (m && m[3] ? +m[3] : MAX_KB) * 1024;
    const bytes = captioned ? Math.min(limit * 0.7, CAPTION_KB * 1024) : limit; // text makes the file bigger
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
    const file = fits[Math.floor(Math.random() * fits.length)][3];
    if (!captioned) {
        r.internalRedirect('/pick/' + file);
        return;
    }
    const enc = s => encodeURIComponent(s.slice(0, 80));
    r.internalRedirect(`/caption?f=${file}&max=${limit}&top=${enc(text.top)}&bottom=${enc(text.bottom)}`);
}

export default { serve };
