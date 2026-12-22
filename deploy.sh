#!/bin/sh
# Usage: ./deploy.sh   (put DEPLOY_CMD in .deploy.env: a command that runs "sh -c" style input as root on the server)
set -e
cd "$(dirname "$0")"
. ./.deploy.env
python3 build.py
COPYFILE_DISABLE=1 tar czf .site.tgz public gifs sized cats.js sizes.js nginx.conf
$DEPLOY_CMD "rm -rf /srv/randomcat.new && mkdir -p /srv/randomcat.new && tar xzf - --no-same-owner -C /srv/randomcat.new &&
chmod -R a+rX /srv/randomcat.new && rm -rf /srv/randomcat && mv /srv/randomcat.new /srv/randomcat &&
cp /srv/randomcat/nginx.conf /etc/nginx/sites-enabled/randomcat && nginx -t && systemctl reload nginx" < .site.tgz
rm .site.tgz
