#!/usr/bin/env bash
# In-place updater for SlowDNS + V2Ray Pro Manager & qxdnstt-server.
# Preserves users.json, config.json, server keys, device limits, and running Xray.
set -euo pipefail

RED='\033[38;5;203m'
GREEN='\033[38;5;48m'
CYAN='\033[38;5;50m'
YELLOW='\033[38;5;220m'
RESET='\033[0m'

log()  { echo -e "${CYAN}[*]${RESET} $*"; }
ok()   { echo -e "${GREEN}[+]${RESET} $*"; }
warn() { echo -e "${YELLOW}[!]${RESET} $*"; }
err()  { echo -e "${RED}[-]${RESET} $*" >&2; exit 1; }

[[ "${EUID:-$(id -u)}" -eq 0 ]] || err "Run as root: sudo bash update-slowdns-v2ray.sh"

REPO_RAW="${SLOWDNS_REPO_RAW:-https://raw.githubusercontent.com/aethxrix/slowdns-v2ray-manager/main}"
case "$(uname -m)" in
  x86_64|amd64) GO_ARCH="amd64" ;;
  aarch64|arm64) GO_ARCH="arm64" ;;
  *) err "Unsupported architecture: $(uname -m)" ;;
esac

QX_URL="${QXDNSTT_URL:-https://github.com/aethxrix/slowdns-v2ray-manager/releases/latest/download/qxdnstt-server-linux-${GO_ARCH}}"

TMP_DIR="$(mktemp -d /tmp/slowdns-upd-XXXXXX)"
trap 'rm -rf "$TMP_DIR"' EXIT

# 1. Safe backup of existing config & users
if [[ -x /usr/local/bin/menu ]]; then
  log "Backing up existing config and users..."
  /usr/local/bin/menu --backup >/dev/null 2>&1 || warn "Backup skipped (continuing)"
fi

# 2. Download & verify menu scripts before replacing live files
log "Downloading latest manager scripts..."
mkdir -p "${TMP_DIR}/slowdns_menu"
for f in __init__.py core.py ui.py cli.py; do
  curl -fsSL --retry 3 --max-time 30 -o "${TMP_DIR}/slowdns_menu/${f}" "${REPO_RAW}/slowdns_menu/${f}"
done
curl -fsSL --retry 3 --max-time 30 -o "${TMP_DIR}/menu" "${REPO_RAW}/menu"
python3 -m py_compile "${TMP_DIR}/menu" "${TMP_DIR}/slowdns_menu/"*.py

# 3. Download latest qxdnstt-server binary
log "Downloading latest qxdnstt-server (${GO_ARCH})..."
curl -fsSL --retry 3 --max-time 60 -o "${TMP_DIR}/qxdnstt-server" "$QX_URL"
test -s "${TMP_DIR}/qxdnstt-server" || err "Downloaded qxdnstt-server is empty"

# 4. Atomically install updated scripts and binary
mkdir -p /usr/local/lib/slowdns-v2ray/slowdns_menu
for f in __init__.py core.py ui.py cli.py; do
  install -m 644 "${TMP_DIR}/slowdns_menu/${f}" "/usr/local/lib/slowdns-v2ray/slowdns_menu/${f}"
done
install -m 755 "${TMP_DIR}/menu" /usr/local/bin/menu
ln -sf /usr/local/bin/menu /usr/local/bin/slowdns-menu
install -m 755 "${TMP_DIR}/qxdnstt-server" /usr/local/bin/qxdnstt-server
ok "Updated manager scripts and qxdnstt-server (${GO_ARCH})"

# 5. Refresh dnstt-server.service flags & restart SlowDNS (Xray stays running)
if [[ -f /etc/slowdns-v2ray/config.json ]]; then
  log "Refreshing dnstt-server.service and restarting SlowDNS..."
  python3 -c '
import sys
sys.path.insert(0, "/usr/local/lib/slowdns-v2ray")
from slowdns_menu import core
core.update_dnstt_service(core.load_config(), restart=True)
'
  ok "dnstt-server restarted (Xray, users, keys, config & limits preserved)"
else
  warn "/etc/slowdns-v2ray/config.json not found; skipped service restart"
fi

echo
ok "Update complete! Run 'menu' to open the updated dashboard."
