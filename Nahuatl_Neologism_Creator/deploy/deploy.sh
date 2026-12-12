#!/usr/bin/env bash
# Run on VPS: bash deploy/deploy.sh
set -e

REPO_DIR="/home/ubuntu/Macehualtlahtol"
SERVICE="neologism"

echo "=== Pulling latest ==="
cd "$REPO_DIR"
git pull

echo "=== Installing Python deps ==="
pip3 install --user flask gunicorn requests

echo "=== Initialising DB ==="
cd "$REPO_DIR/Nahuatl_Neologism_Creator"
python3 db.py

echo "=== Installing & restarting service ==="
sudo cp deploy/neologism.service /etc/systemd/system/${SERVICE}.service
sudo systemctl daemon-reload
sudo systemctl enable $SERVICE
sudo systemctl restart $SERVICE
sudo systemctl status $SERVICE --no-pager

echo ""
echo "=== Installing nginx block ==="
sudo cp deploy/neologism.nginx /etc/nginx/sites-available/${SERVICE}
sudo ln -sf /etc/nginx/sites-available/${SERVICE} /etc/nginx/sites-enabled/${SERVICE}
sudo nginx -t && sudo systemctl reload nginx

echo ""
echo "Done. Test with:"
echo "  curl http://localhost:8001/health"
