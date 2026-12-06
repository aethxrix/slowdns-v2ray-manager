#!/usr/bin/env bash
# ==============================================================================
# Slow DNS + V2Ray Manager v1.0.0 — Clean Uninstaller (Reset VPS)
# Protected Release — Script by Terousd | https://t.me/about_terousd
# ==============================================================================
set -euo pipefail
[[ ${EUID:-$(id -u)} -eq 0 ]] || { echo "Please run as root (sudo bash $0)." >&2; exit 1; }
if ! command -v openssl >/dev/null 2>&1; then
    apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openssl >/dev/null
fi
_K="QBI/S/Z93NlwhUjoWUoI3/7oumrZC4+3"
_PAYLOAD="$(cat << 'TEROUSD_ENC_EOF'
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
imW4OBJm0ibsvuUg2erapw==
TEROUSD_ENC_EOF
)"
_DEC="$(printf '%s\n' "$_PAYLOAD" | openssl enc -d -aes-256-cbc -pbkdf2 -iter 50000 -a -pass "pass:$_K")" || {
    echo "Integrity/decryption error." >&2; exit 1;
}
eval "$_DEC"
