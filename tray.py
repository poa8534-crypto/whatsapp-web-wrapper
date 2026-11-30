#!/usr/bin/python3
"""Tray icon for the WhatsApp Web wrapper.  usage: tray.py LOCKFILE CLASS COMMAND...

Starts COMMAND (Chromium) and owns its window. Minimising hides it to the tray.
Closing it ends Chromium's page, so the page is reopened hidden to keep
notifications coming; Quit in the menu really quits. A second start just shows
the first one's window.
"""
import fcntl
import os
import signal
import subprocess
import sys
import time
import warnings

# Taken before GTK loads: it removes options it knows (--class) from sys.argv.
ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]

import gi
gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("GdkX11", "3.0")
gi.require_version("Wnck", "3.0")
from gi.repository import Gdk, GdkX11, GLib, Gtk, Wnck

warnings.filterwarnings("ignore", category=DeprecationWarning)
INSTANCE = "web.whatsapp.com"  # the app window; chat links open with another one


class Tray:
    def __init__(self, wm_class, command):
        self.wm_class, self.command = wm_class, command
        self.win = self.proc = None
        self.procs = []         # every one started, so finished ones get reaped
        self.pid = 0            # Chromium's main process
        self.hide_next = False  # minimise the window as soon as it opens
        self.quitting = False
        self.show_asked = False # asked for while no window was open
        self.waited = 0
        self.reopens = []       # recent times, to stop a crash loop

        self.menu = Gtk.Menu()
        for label, action in (("Show / hide", self.toggle), ("Quit", self.quit)):
            item = Gtk.MenuItem(label=label)
            item.connect("activate", action)
            self.menu.append(item)
        self.menu.show_all()
        self.icon = Gtk.StatusIcon.new_from_icon_name("whatsapp-web-wrapper")
        self.icon.set_title("WhatsApp Web (unofficial)")
        self.icon.set_tooltip_text("WhatsApp Web (unofficial)")
        self.icon.connect("activate", self.toggle)
        self.icon.connect("popup-menu", lambda i, b, t: self.menu.popup(
            None, None, Gtk.StatusIcon.position_menu, i, b, t))

        self.screen = Wnck.Screen.get_default()
        self.screen.connect("window-opened", lambda s, w: self.adopt(w))
        self.screen.connect("window-closed", self.on_closed)
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGUSR1, self.on_usr1)
        for s in (signal.SIGTERM, signal.SIGINT):
            GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, s, self.quit)
        self.spawn(hidden=False)

    def spawn(self, hidden):
        self.hide_next = hidden
        self.proc = subprocess.Popen(self.command, stdin=subprocess.DEVNULL)
        self.procs.append(self.proc)
        self.pid = self.proc.pid

    def running(self):
        self.procs = [p for p in self.procs if p.poll() is None]
        if self.proc in self.procs:
            return True
        # Chromium may have handed the start over to a process already running.
        if self.pid == self.proc.pid:
            return False
        try:
            os.kill(self.pid, 0)
            return True
        except ProcessLookupError:
            return False

    def adopt(self, w):
        if (self.win is None and w.get_class_group_name() == self.wm_class
                and w.get_class_instance_name() == INSTANCE):
            self.win = w
            self.pid = w.get_pid() or self.pid
            w.connect("state-changed", lambda *a: self.sync())
            if self.hide_next:
                w.minimize()
            self.hide_next = False
            self.sync()

    def on_closed(self, _screen, w):
        if w != self.win:
            return
        self.win = None
        if not self.quitting:
            self.waited = 0
            GLib.timeout_add(500, self.reopen)

    def reopen(self):
        """Wait for the old Chromium to finish, then start again hidden."""
        if self.quitting or self.win:
            return False
        self.waited += 1
        if self.running() and self.waited < 10:
            return True  # still saving; or a chat link window keeps it alive
        now = time.monotonic()
        self.reopens = [t for t in self.reopens if now - t < 60] + [now]
        if len(self.reopens) > 3:
            print("window closed repeatedly; quitting", file=sys.stderr)
            self.quit()
            return False
        self.spawn(hidden=not self.want_shown())
        return False

    def want_shown(self):
        shown, self.show_asked = self.show_asked, False
        return shown

    def sync(self):
        """Off the taskbar exactly while minimised."""
        if not self.win:
            return
        hidden = self.win.is_minimized()
        if self.win.is_skip_tasklist() != hidden:
            self.win.set_skip_tasklist(hidden)
            self.win.set_skip_pager(hidden)

    def show(self):
        if self.win:
            self.win.activate(GdkX11.x11_get_server_time(Gdk.get_default_root_window()))
        else:  # between windows: show it when it opens
            self.hide_next = False
            self.show_asked = True

    def on_usr1(self):
        self.show()
        return True

    def toggle(self, *_):
        if self.win and not self.win.is_minimized():
            self.win.minimize()
        else:
            self.show()

    def quit(self, *_):
        if not self.quitting:
            self.quitting = True
            self.icon.set_visible(False)
            if self.running():
                try:
                    os.kill(self.pid, signal.SIGTERM)  # Chromium saves and exits
                except ProcessLookupError:
                    pass
            self.deadline = time.monotonic() + 15
            GLib.timeout_add(200, self.finish)
        return True

    def finish(self):
        if self.running() and time.monotonic() < self.deadline:
            return True
        Gtk.main_quit()
        return False


def main():
    lock = open(ARGS[0], "a+")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.seek(0)
        os.kill(int(lock.read()), signal.SIGUSR1)
        return
    # Ignored until the tray is ready, so an early second start cannot kill it.
    signal.signal(signal.SIGUSR1, signal.SIG_IGN)
    lock.truncate(0)
    lock.write(str(os.getpid()))
    lock.flush()
    tray = Tray(ARGS[1], ARGS[2:])  # keep a reference
    Gtk.main()
    del tray


if __name__ == "__main__":
    main()
