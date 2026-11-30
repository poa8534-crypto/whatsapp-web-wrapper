<p align="center"><img src="icon.svg" width="112" alt="Logo: a white chat bubble on indigo"></p>

# WhatsApp Web (unofficial)

A launcher that opens the official https://web.whatsapp.com in its own Chromium
window with a separate profile. Not made or endorsed by WhatsApp or Meta. It uses
no WhatsApp protocol libraries and does not touch page content.

Built for Linux with X11 and tested on Kali with XFCE. Needs `chromium`, `python3-gi`
and the GTK 3 and Wnck 3 GObject bindings (`gir1.2-gtk-3.0`, `gir1.2-wnck-3.0`).
Without the bindings it still runs, as a plain window with no tray.

"WhatsApp" is a trademark of its owner and is used here only to say what this opens.

## Pictures
The official WhatsApp Web login page in the app's window (QR code blurred). The page
and the WhatsApp logo on it belong to WhatsApp and are not part of this project.

![The app window showing the WhatsApp Web login page](screenshots/window.png)

The tray icon:

<img src="screenshots/tray.png" width="68" alt="The chat bubble icon in the system tray">

## Use
- Install: `./install.sh`
- Run: desktop icon or app menu, "WhatsApp Web (unofficial)", or `~/.local/bin/whatsapp-web-wrapper`
- Link: on the phone, WhatsApp > Linked devices > Link a device, then scan the QR code
- Uninstall: Quit from the tray first, then `./uninstall.sh`, or `./uninstall.sh --purge` to also delete the sign-in.
  Before purging, log the device out from the phone's Linked devices list.

## Behaviour
- The sign-in is stored in `~/.local/share/whatsapp-web-wrapper/profile`. It is not
  protected by the keyring (`--password-store=basic`), so anything running as your
  user can read it.
- Notifications: allow them when WhatsApp Web asks. They need the window to stay
  open or in the tray. Quitting stops them.
- Tray: click the icon to show or hide the window; right-click for Quit. Minimise
  hides it. Closing it reopens WhatsApp hidden after a few seconds (this ends any
  call in progress). Only Quit stops the app.
- Links clicked in chats open in your default browser. A small bundled extension passes
  the address of newly opened tabs to `xdg-open`; it cannot read page content. A blank
  window may flash briefly.
- Updates come from the system `chromium` package.

## Not tested
The tray icon's clicks and menu, staying signed in after a restart, notifications while hidden, calls, file transfers, logging out with the app open,
and other desktops or Wayland.
