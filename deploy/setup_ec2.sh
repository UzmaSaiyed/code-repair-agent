#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
sudo apt-get install -y docker.io git python3-venv
sudo usermod -aG docker "$USER"

# Small instances need swap for the pip install.
if [ ! -f /swapfile ]; then
  sudo fallocate -l 2G /swapfile
  sudo chmod 600 /swapfile
  sudo mkswap /swapfile
  sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
fi

cd "$HOME"
[ -d code-repair-agent ] || git clone https://github.com/UzmaSaiyed/code-repair-agent.git
cd code-repair-agent
python3 -m venv venv
./venv/bin/pip install -r requirements-serve.txt
sudo docker build -t repair-sandbox sandbox

sudo cp deploy/code-repair-api.service deploy/code-repair-ui.service /etc/systemd/system/
sudo systemctl daemon-reload
echo "Setup done. Next: create /etc/code-repair.env, then start the services."