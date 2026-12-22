// Runs inside nginx (njs). /500x100.gif or /500x100?.png: a random cat that fits in 500 by 100.
import sizes from 'sizes.js';

function fit(r) {
    const box = r.uri.match(/\d+/g).map(Number);
    // For each cat, its largest copy that fits (copies are sorted largest first).
    const fits = sizes
        .map(copies => copies.find(c => c[0] <= box[0] && c[1] <= box[1]))
        .filter(c => c);
    if (!fits.length) {
        r.return(404, 'No cat is that small.\n');
        return;
    }
    r.internalRedirect('/fit/' + fits[Math.floor(Math.random() * fits.length)][2]);
}

export default { fit };
