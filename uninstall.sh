#!/bin/sh
# Removes the app. With --purge, also deletes the saved sign-in and chat cache.
set -e
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
DESK="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
rm -f "$DESK/whatsapp-web-wrapper.desktop" \
      "$DATA/whatsapp-web-wrapper/tray.py" \
      "$HOME/.local/bin/whatsapp-web-wrapper" \
      "$DATA/applications/whatsapp-web-wrapper.desktop" \
      "$DATA/icons/hicolor/scalable/apps/whatsapp-web-wrapper.svg"
update-desktop-database "$DATA/applications" 2>/dev/null || true
if [ "$1" = "--purge" ]; then
    rm -rf "$DATA/whatsapp-web-wrapper"
    echo "Removed, including the saved sign-in."
else
    echo "Removed. Sign-in kept in $DATA/whatsapp-web-wrapper (use --purge to delete)."
fi
