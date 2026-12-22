#!/bin/sh
# Build, send only what changed, and reload nginx. See README.md for .deploy.env.
set -e
cd "$(dirname "$0")"
. ./.deploy.env
export RSYNC_RSH
python3 build.py
D=server:/srv/randomcat/
# GIFs first, and old ones removed last, so the list never names a missing file.
rsync -rt gifs sized "$D"
rsync -rt public caption cats.js sizes.js nginx.conf "$D"
$RUN "chmod -R a+rX /srv/randomcat && mkdir -p /var/cache/nginx &&
cp /srv/randomcat/caption/randomcat-caption.service /etc/systemd/system/ && systemctl daemon-reload &&
systemctl enable -q randomcat-caption && systemctl restart randomcat-caption && cp /srv/randomcat/nginx.conf /etc/nginx/sites-enabled/randomcat && nginx -t && systemctl reload nginx"
rsync -rt --delete gifs sized "$D"
