#!/usr/bin/env python3
"""Plain GTK file manager for the emulated PB629 microSD card."""

import os
import subprocess
import sys

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk  # noqa: E402

DEV = os.path.expanduser("~/pocketbook-dev/pb629-dev")
IMAGE = os.environ.get("PB629_SDCARD", os.path.join(DEV, "sdcard.img"))
SPEC = f"{IMAGE}@@1048576"
QMP = os.path.expanduser(
    "~/pocketbook-dev/eink-emulator/machines/pb629/pb629.qmp.sock"
)
EINK = os.path.expanduser("~/pocketbook-dev/eink-emulator")
STOP = os.path.join(DEV, "scripts", "emu-stop.sh")


def run(args, timeout=15):
    try:
        result = subprocess.run(
            args, capture_output=True, text=True, timeout=timeout
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return 1, "", str(error)
    return result.returncode, result.stdout, result.stderr


def emulator_running():
    if not os.path.exists(QMP):
        return False
    code, _, _ = run(
        [
            os.path.join(EINK, ".venv", "bin", "python"),
            os.path.join(EINK, "scripts", "eink-qmp.py"),
            "--machine",
            "pb629",
            "status",
        ],
        timeout=3,
    )
    return code == 0


def card_names():
    code, out, err = run(["mdir", "-b", "-i", SPEC, "::/"])
    if code != 0:
        return None, err.strip() or "Cannot read the SD card image."
    names = []
    for line in out.splitlines():
        line = line.strip()
        if not line.startswith("::/"):
            continue
        name = line[3:]
        if name and name not in (".", ".."):
            names.append(name)
    return names, ""


class CardWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="PocketBook SD Card")
        self.set_default_size(560, 480)
        self.set_border_width(10)
        self.connect("destroy", Gtk.main_quit)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.add(box)

        self.status = Gtk.Label(label="", xalign=0)
        box.pack_start(self.status, False, False, 0)

        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        box.pack_start(scroller, True, True, 0)

        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        scroller.add(self.listbox)

        buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        box.pack_start(buttons, False, False, 0)

        self.add_button = Gtk.Button(label="Add file")
        self.add_button.connect("clicked", self.on_add)
        buttons.pack_start(self.add_button, False, False, 0)

        self.save_button = Gtk.Button(label="Save selected")
        self.save_button.connect("clicked", self.on_save)
        buttons.pack_start(self.save_button, False, False, 0)

        self.delete_button = Gtk.Button(label="Delete selected")
        self.delete_button.connect("clicked", self.on_delete)
        buttons.pack_start(self.delete_button, False, False, 0)

        self.refresh_button = Gtk.Button(label="Refresh")
        self.refresh_button.connect("clicked", lambda _b: self.refresh())
        buttons.pack_start(self.refresh_button, False, False, 0)

        self.stop_button = Gtk.Button(label="Stop emulator")
        self.stop_button.connect("clicked", self.on_stop)
        buttons.pack_end(self.stop_button, False, False, 0)

        self.refresh()

    def message(self, text, error=False):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.ERROR if error else Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=text,
        )
        dialog.run()
        dialog.destroy()

    def ensure_stopped(self):
        if emulator_running():
            self.message("The emulator is running. Stop it before changing the card.")
            self.refresh()
            return False
        return True

    def selected(self):
        row = self.listbox.get_selected_row()
        if row is None:
            self.message("Select a file first.")
            return None
        label = row.get_child()
        if not isinstance(label, Gtk.Label):
            return None
        return label.get_text()

    def set_writable(self, writable):
        for button in (
            self.add_button,
            self.save_button,
            self.delete_button,
        ):
            button.set_sensitive(writable)

    def refresh(self):
        for child in self.listbox.get_children():
            self.listbox.remove(child)

        if emulator_running():
            self.status.set_text("Emulator is running. Stop it to change the card.")
            self.stop_button.set_sensitive(True)
            self.set_writable(False)
            row = Gtk.ListBoxRow()
            row.add(Gtk.Label(label="Stop the emulator, then press Refresh.", xalign=0))
            self.listbox.add(row)
            self.listbox.show_all()
            return

        self.stop_button.set_sensitive(False)
        self.set_writable(True)
        names, error = card_names()
        if names is None:
            self.status.set_text(error)
            self.message(error, error=True)
            return

        for name in names:
            row = Gtk.ListBoxRow()
            label = Gtk.Label(label=name, xalign=0)
            label.set_margin_top(4)
            label.set_margin_bottom(4)
            label.set_margin_start(6)
            row.add(label)
            self.listbox.add(row)

        self.status.set_text(
            f"{len(names)} item(s) on the card. Image: {IMAGE}"
        )
        self.listbox.show_all()

    def on_add(self, _button):
        if not self.ensure_stopped():
            return
        dialog = Gtk.FileChooserDialog(
            title="Add a file to the SD card",
            transient_for=self,
            action=Gtk.FileChooserAction.OPEN,
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN,
            Gtk.ResponseType.OK,
        )
        response = dialog.run()
        path = dialog.get_filename()
        dialog.destroy()
        if response != Gtk.ResponseType.OK or not path:
            return

        code, _, err = run(["mcopy", "-o", "-i", SPEC, path, "::/"])
        if code != 0:
            self.message(err.strip() or "Copy failed.", error=True)
        self.refresh()

    def on_save(self, _button):
        if not self.ensure_stopped():
            return
        name = self.selected()
        if not name:
            return
        if name.endswith("/"):
            name = name.rstrip("/")

        dialog = Gtk.FileChooserDialog(
            title="Save a copy",
            transient_for=self,
            action=Gtk.FileChooserAction.SAVE,
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_SAVE,
            Gtk.ResponseType.OK,
        )
        dialog.set_current_name(os.path.basename(name))
        dialog.set_do_overwrite_confirmation(True)
        response = dialog.run()
        path = dialog.get_filename()
        dialog.destroy()
        if response != Gtk.ResponseType.OK or not path:
            return

        code, _, err = run(["mcopy", "-o", "-i", SPEC, f"::/{name}", path])
        if code != 0:
            self.message(err.strip() or "Copy failed.", error=True)
        else:
            self.message(f"Saved to {path}")

    def on_delete(self, _button):
        if not self.ensure_stopped():
            return
        name = self.selected()
        if not name:
            return
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=f"Delete {name}?",
        )
        response = dialog.run()
        dialog.destroy()
        if response != Gtk.ResponseType.YES:
            return

        command = "mdeltree" if name.endswith("/") else "mdel"
        code, _, err = run([command, "-i", SPEC, f"::/{name}"])
        if code != 0:
            self.message(err.strip() or "Delete failed.", error=True)
        self.refresh()

    def on_stop(self, _button):
        if not emulator_running():
            self.refresh()
            return
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Stop the emulator and close its window?",
        )
        response = dialog.run()
        dialog.destroy()
        if response != Gtk.ResponseType.YES:
            return
        run([STOP], timeout=20)
        self.refresh()


def main():
    window = CardWindow()
    window.show_all()
    Gtk.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
