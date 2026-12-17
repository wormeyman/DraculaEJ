#!/usr/bin/env python3
"""Opt-in macOS-feel extras for DraculaEJ. Run with ./install.sh --tweaks.

Not part of the theme itself: these change keyboard shortcuts and add a
clipboard tool. Each step is safe to run again.

1. Tiling on Meta+Alt+arrows (Ctrl+Opt+arrows under Toshy on a Mac keyboard,
   the same keys as Rectangle). KDE's own Meta+arrows stay too. KWin's
   "Switch to Window Left/Right/Up/Down" loses Meta+Alt+arrows to make room.
2. A Klipper "Clean text" action, opened with Meta+Shift+V. It runs
   ~/.local/bin/clipclean, which strips tracking parameters, invisible
   characters, curly quotes and more (see tweaks/clipclean). A systemd user
   timer refreshes its ClearURLs rules monthly.
3. Date and time keys in Toshy, if it is installed: Ctrl+Alt+Meta+Shift+D
   types today's date, Ctrl+Alt+Meta+Shift+S the Unix time (see
   tweaks/toshy_keys.py, which also runs on its own and has --remove).

Must run inside the Plasma session (it talks to kglobalaccel over D-Bus), and
restarts plasmashell once when it first adds the Klipper action.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from collections.abc import Collection
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
BIN = HOME / ".local" / "bin"
UNITS = HOME / ".config" / "systemd" / "user"

# Qt key codes: modifier bits plus the key.
META, SHIFT, ALT = 0x10000000, 0x02000000, 0x08000000
KEY = {"Left": 0x01000012, "Up": 0x01000013, "Right": 0x01000014, "Down": 0x01000015, "V": 0x56}

# KWin action name, direction key.
TILES = [("Left", "Left"), ("Right", "Right"), ("Top", "Up"), ("Bottom", "Down")]

KLIPPER_ACTION = {
    "Description": "Clean text (Pure Paste style)",
    "Regexp": r"\S",
    "Automatic": "false",
    "Number of commands": "1",
}
KLIPPER_COMMAND = {
    # Not %s: clipclean reads the clipboard itself, so the text never lands in
    # the process list (see tweaks/clipclean).
    "Commandline": f"{BIN / 'clipclean'} --from-clipboard",
    "Description": "Clean text",
    "Enabled": "true",
    "Icon": "edit-clear-all",
    "Output": "1",  # replace the clipboard entry with the output
}


def run(*args: str) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout.strip()


# --- kglobalaccel ----------------------------------------------------------

def kga(method: str, signature: str, *args: str) -> str:
    return run("busctl", "--user", "call", "org.kde.kglobalaccel", "/kglobalaccel",
               "org.kde.KGlobalAccel", method, signature, *args)


def keys_of(component: str, action: str) -> list[int]:
    # Reply looks like: a(ai) 2 4 285212690 0 0 0 4 419430418 0 0 0
    parts = kga("shortcutKeys", "as", "4", component, action, "", "").split()[2:]
    return [int(parts[i + 1]) for i in range(0, len(parts), 5) if int(parts[i + 1])]


def set_keys(component: str, action: str, keys: list[int]) -> None:
    args = [str(len(keys))]
    for k in keys:
        args += ["4", str(k), "0", "0", "0"]
    kga("setForeignShortcutKeys", "asa(ai)", "4", component, action, "", "", *args)


def owner_of(key: int) -> tuple[str, str] | None:
    parts = kga("action", "i", str(key)).split('"')
    return (parts[1], parts[3]) if len(parts) > 3 else None  # noqa: PLR2004 - fields 1 and 3


def bind(component: str, action: str, key: int, may_take_from: Collection[str] = frozenset()) -> None:
    """Add key to an action, taking it from an action in may_take_from only."""
    owner = owner_of(key)
    if owner == (component, action):
        print(f"  {action}: already set")
        return
    if owner:
        if owner[0] != component or owner[1] not in may_take_from:
            print(f"  {action}: SKIPPED, key is used by {owner[0]} / {owner[1]}")
            return
        set_keys(*owner, [k for k in keys_of(*owner) if k != key])
        print(f"  took the key from {owner[1]}")
    set_keys(component, action, [*keys_of(component, action), key])
    print(f"  {action}: set")


def tiling() -> None:
    print("Tiling on Meta+Alt+arrows:")
    for tile, key in TILES:
        bind("kwin", f"Window Quick Tile {tile}", META | ALT | KEY[key],
             may_take_from={f"Switch Window {d}" for d in ("Left", "Right", "Up", "Down")})


# --- Klipper action --------------------------------------------------------

def kread(group: str, key: str) -> str:
    return run("kreadconfig6", "--file", "plasmashellrc", "--group", group, "--key", key)


def kwrite(group: str, key: str, value: str) -> None:
    run("kwriteconfig6", "--file", "plasmashellrc", "--group", group, "--key", key, value)


def install_clipclean() -> None:
    BIN.mkdir(parents=True, exist_ok=True)
    shutil.copy2(HERE / "clipclean", BIN / "clipclean")
    (BIN / "clipclean").chmod(0o755)
    print("Installed", BIN / "clipclean")
    print(" ", run(str(BIN / "clipclean"), "--update-rules"))

    UNITS.mkdir(parents=True, exist_ok=True)
    for unit in ("clipclean-rules.service", "clipclean-rules.timer"):
        shutil.copy2(HERE / unit, UNITS / unit)
    run("systemctl", "--user", "daemon-reload")
    run("systemctl", "--user", "enable", "--now", "clipclean-rules.timer")
    print("  monthly rules update: clipclean-rules.timer enabled")


def klipper_action() -> bool:
    """Add or update the action. Returns True if plasmashell must reload."""
    count = int(kread("General", "Number of Actions") or 0)
    index = next((i for i in range(count)
                  if "clipclean" in kread(f"Action_{i}/Command_0", "Commandline")), count)
    group = f"Action_{index}"
    wanted = [(group, KLIPPER_ACTION), (f"{group}/Command_0", KLIPPER_COMMAND)]
    changed = index == count or any(
        kread(g, k) != v for g, values in wanted for k, v in values.items())
    if not changed:
        print("Klipper action: already set")
        return False
    for g, values in wanted:
        for k, v in values.items():
            kwrite(g, k, v)
    if index == count:
        kwrite("General", "Number of Actions", str(count + 1))
    print(f"Klipper action: written as {group}")
    return True


def main() -> int:
    if not shutil.which("busctl") or not shutil.which("kwriteconfig6"):
        print("Needs busctl and kwriteconfig6 (a KDE Plasma 6 session).", file=sys.stderr)
        return 1
    tiling()
    install_clipclean()
    reload = klipper_action()
    print("Clean text shortcut (Meta+Shift+V):")
    bind("plasmashell", "repeat_action", META | SHIFT | KEY["V"])
    if reload:
        print("Restarting plasmashell so Klipper loads the action...")
        run("systemctl", "--user", "restart", "plasma-plasmashell.service")
    result = subprocess.run([sys.executable, "-I", str(HERE / "toshy_keys.py")], text=True,
                            capture_output=True, check=False)
    print((result.stdout + result.stderr).strip())
    print("Tweaks applied.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
