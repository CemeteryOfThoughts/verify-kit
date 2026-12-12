#!/usr/bin/env bash
# Deploy the verify kit on a fresh Ubuntu/Debian VPS.
# Run as root after DNS points at this box:
#   bash setup.sh
set -euo pipefail

DOMAIN="cemeteryofthoughts.com"
APP_DIR="/opt/verify-kit"

apt-get update
apt-get install -y python3 python3-venv python3-pip nginx certbot python3-certbot-nginx ufw

# firewall
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw --force enable

mkdir -p "$APP_DIR"
# copy the verify-kit contents here before running, or clone your repo into it
if [ ! -f "$APP_DIR/app.py" ]; then
  echo "Put app.py, bot.py, templates/ into $APP_DIR first." >&2
  exit 1
fi

cd "$APP_DIR"
python3 -m venv venv
venv/bin/pip install --upgrade pip
venv/bin/pip install -r requirements.txt

# .env must exist and be filled
if [ ! -f "$APP_DIR/.env" ]; then
  echo "Create $APP_DIR/.env from .env.example first." >&2
  exit 1
fi

install -m 644 deploy/verify-web.service /etc/systemd/system/verify-web.service
install -m 644 deploy/verify-bot.service /etc/systemd/system/verify-bot.service
install -m 644 deploy/nginx.conf /etc/nginx/sites-available/verify
ln -sf /etc/nginx/sites-available/verify /etc/nginx/sites-enabled/verify
rm -f /etc/nginx/sites-enabled/default

chown -R www-data:www-data "$APP_DIR"

nginx -t
systemctl daemon-reload
systemctl enable --now verify-web verify-bot
nginx -t && systemctl reload nginx

certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --redirect -m admin@"$DOMAIN" --agree-tos -n

systemctl restart verify-web verify-bot
echo "Done. Check: systemctl status verify-web verify-bot"
