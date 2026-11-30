#!/bin/sh
# Per-user install; no root needed.
set -e
cd "$(dirname "$0")"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
BIN="$HOME/.local/bin/whatsapp-web-wrapper"
command -v chromium >/dev/null || { echo "chromium is not installed" >&2; exit 1; }

install -Dm755 whatsapp-web-wrapper "$BIN"
install -Dm644 tray.py "$DATA/whatsapp-web-wrapper/tray.py"
APP="$DATA/whatsapp-web-wrapper"
install -Dm755 open-link "$APP/open-link"
install -Dm644 link-opener/manifest.json "$APP/link-opener/manifest.json"
install -Dm644 link-opener/background.js "$APP/link-opener/background.js"
mkdir -p "$APP/profile/NativeMessagingHosts"
chmod 700 "$APP/profile"
cat > "$APP/profile/NativeMessagingHosts/whatsapp_web_wrapper.open_link.json" <<HOST
{
  "name": "whatsapp_web_wrapper.open_link",
  "description": "Opens chat links in the default browser",
  "path": "$APP/open-link",
  "type": "stdio",
  "allowed_origins": ["chrome-extension://mcofeilngmipkiljgfcbkngaopokanlo/"]
}
HOST
install -Dm644 icon.svg "$DATA/icons/hicolor/scalable/apps/whatsapp-web-wrapper.svg"
mkdir -p "$DATA/applications"
cat > "$DATA/applications/whatsapp-web-wrapper.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=WhatsApp Web (unofficial)
Comment=Unofficial window for web.whatsapp.com
Exec="$BIN"
Icon=whatsapp-web-wrapper
Terminal=false
Categories=Network;InstantMessaging;
Keywords=whatsapp;chat;messages;
StartupWMClass=WhatsAppWebWrapper
DESKTOP
update-desktop-database "$DATA/applications" 2>/dev/null || true

# Desktop icon, marked trusted so XFCE starts it without a warning.
DESK="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
if [ -d "$DESK" ] && [ "$DESK" != "$HOME" ]; then
    ICON="$DESK/whatsapp-web-wrapper.desktop"
    install -m755 "$DATA/applications/whatsapp-web-wrapper.desktop" "$ICON"
    gio set -t string "$ICON" metadata::xfce-exe-checksum "$(sha256sum "$ICON" | cut -d' ' -f1)" 2>/dev/null || true
fi
echo "Installed. Look for 'WhatsApp Web (unofficial)' in the app menu."
