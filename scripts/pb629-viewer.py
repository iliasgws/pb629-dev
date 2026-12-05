#!/usr/bin/env python3
"""PB629 reader window: live VNC screen with the physical bottom buttons."""

import signal

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("GtkVnc", "2.0")
from gi.repository import Gdk, Gtk, GtkVnc  # noqa: E402

HOST = "127.0.0.1"
PORT = "5901"
SCREEN_W = 758
SCREEN_H = 1024

CSS = b"""
window.reader-window { background: #0d0f12; }
.body {
    background: #1b1f25;
    border-radius: 22px;
    border: 1px solid #343b44;
}
.screen-frame {
    background: #050607;
    border-radius: 4px;
    border: 2px solid #050607;
}
.wordmark {
    color: #f1f2f3;
    font-family: Sans;
    font-size: 17px;
    font-weight: bold;
    letter-spacing: 0.3px;
}
.pbutton {
    background: #0a0c0f;
    color: #d9dde2;
    border: 1px solid #39414a;
    border-radius: 10px;
    padding: 6px 14px;
    min-width: 74px;
    min-height: 40px;
}
.pbutton:hover { background: #28303a; }
.pbutton:active { background: #3b4653; }
.status { color: #8b949e; font-size: 11px; }
"""


class ReaderWindow(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="PocketBook Verse (PB629)")
        self.set_default_size(700, 980)
        self.set_size_request(520, 720)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.get_style_context().add_class("reader-window")
        self.connect("destroy", Gtk.main_quit)

        css = Gtk.CssProvider()
        css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        root.set_border_width(14)
        self.add(root)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        body.get_style_context().add_class("body")
        body.set_border_width(14)
        root.pack_start(body, True, True, 0)

        frame = Gtk.Frame()
        frame.get_style_context().add_class("screen-frame")
        frame.set_shadow_type(Gtk.ShadowType.NONE)
        body.pack_start(frame, True, True, 0)

        aspect = Gtk.AspectFrame(
            xalign=0.5, yalign=0.5, ratio=SCREEN_W / SCREEN_H,
            obey_child=False, shadow_type=Gtk.ShadowType.NONE
        )
        frame.add(aspect)

        self.display = GtkVnc.Display()
        self.display.set_shared_flag(True)
        self.display.set_scaling(True)
        self.display.set_pointer_force_visible(True)
        self.display.set_pointer_local(True)
        self.pointer_cursor = Gdk.Cursor.new_from_name(
            Gdk.Display.get_default(), "default"
        )
        aspect.add(self.display)

        bottom = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        body.pack_start(bottom, False, False, 2)

        wordmark = Gtk.Label(label="PocketBook")
        wordmark.set_halign(Gtk.Align.START)
        wordmark.set_margin_start(16)
        wordmark.set_margin_top(4)
        wordmark.get_style_context().add_class("wordmark")
        bottom.pack_start(wordmark, False, False, 0)

        buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        buttons.set_margin_start(14)
        buttons.set_margin_end(14)
        buttons.set_margin_bottom(6)
        bottom.pack_start(buttons, False, False, 0)

        self.add_button(buttons, "go-home-symbolic", "Home", Gdk.KEY_Home)
        buttons.pack_start(Gtk.Box(), True, True, 0)
        self.add_button(buttons, "go-previous-symbolic", "Previous page", Gdk.KEY_Page_Up)
        self.add_button(buttons, "go-next-symbolic", "Next page", Gdk.KEY_Page_Down)
        buttons.pack_start(Gtk.Box(), True, True, 0)
        self.add_button(buttons, "system-shutdown-symbolic", "Menu / On-Off", Gdk.KEY_Escape)

        self.status = Gtk.Label(label="Connecting to emulator ...")
        self.status.set_halign(Gtk.Align.CENTER)
        self.status.get_style_context().add_class("status")
        bottom.pack_start(self.status, False, False, 0)

        self.display.connect("vnc-connected", self.on_connected)
        self.display.connect("vnc-disconnected", self.on_disconnected)
        self.display.connect("realize", self.keep_cursor_visible)
        self.display.connect_after("enter-notify-event", self.keep_cursor_visible)
        self.display.connect_after("motion-notify-event", self.keep_cursor_visible)
        self.display.connect_after("button-press-event", self.keep_cursor_visible)
        self.connect("key-press-event", self.on_key)

        if not self.display.open_host(HOST, PORT):
            self.status.set_text("Cannot connect to 127.0.0.1:5901")

    def add_button(self, box, icon, tooltip, keyval) -> None:
        button = Gtk.Button()
        button.get_style_context().add_class("pbutton")
        button.set_tooltip_text(tooltip)
        image = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
        button.add(image)
        button.connect("clicked", lambda _b: self.send_key(keyval))
        box.pack_start(button, False, False, 0)

    def send_key(self, keyval) -> None:
        self.display.send_keys([keyval])
        self.display.grab_focus()

    def keep_cursor_visible(self, *_args) -> bool:
        window = self.display.get_window()
        if window is not None:
            window.set_cursor(self.pointer_cursor)
        return False

    def on_connected(self, *_args) -> None:
        self.display.set_pointer_force_visible(True)
        self.display.set_pointer_local(True)
        self.keep_cursor_visible()
        self.status.set_text("Connected. Click the screen to tap.")

    def on_disconnected(self, *_args) -> None:
        self.status.set_text("Emulator disconnected.")

    def on_key(self, _widget, event) -> bool:
        self.display.send_keys([event.keyval])
        return True


def main() -> int:
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    window = ReaderWindow()
    window.show_all()
    Gtk.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
