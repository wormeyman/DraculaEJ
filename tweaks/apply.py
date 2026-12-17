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

    python3 tweaks/apply.py --remove

takes all three out again: the keys go back to KWin's own actions, the Klipper
action, clipclean, its rules and its timer are deleted, and the Toshy block is
removed. It restarts plasmashell if it removed the Klipper action.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from collections.abc import Collection
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
BIN = HOME / ".local" / "bin"
UNITS = HOME / ".config" / "systemd" / "user"
UNIT_FILES = ("clipclean-rules.service", "clipclean-rules.timer")
# Where clipclean keeps its rules (same rule as RULES_PATH in tweaks/clipclean).
RULES = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local" / "share") / "clipclean"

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
# Every key Klipper itself saves for an action and for each of its commands.
ACTION_KEYS = ("Description", "Regexp", "Automatic", "Number of commands")
COMMAND_KEYS = ("Commandline", "Description", "Enabled", "Icon", "Output")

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
    return run(
        "busctl",
        "--user",
        "call",
        "org.kde.kglobalaccel",
        "/kglobalaccel",
        "org.kde.KGlobalAccel",
        method,
        signature,
        *args,
    )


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


def unbind(component: str, action: str, key: int, give_back_to: str = "") -> None:
    """Take key off an action, and give it back to give_back_to if nothing else has it.

    Only a key this action held is given back: with no earlier apply, nothing
    moves.
    """
    keys = keys_of(component, action)
    if key not in keys:
        print(f"  {action}: not set")
        return
    set_keys(component, action, [k for k in keys if k != key])
    print(f"  {action}: removed")
    if give_back_to and owner_of(key) is None:
        set_keys(component, give_back_to, [*keys_of(component, give_back_to), key])
        print(f"  gave the key back to {give_back_to}")


def tiling() -> None:
    print("Tiling on Meta+Alt+arrows:")
    for tile, key in TILES:
        bind(
            "kwin",
            f"Window Quick Tile {tile}",
            META | ALT | KEY[key],
            may_take_from={f"Switch Window {d}" for d in ("Left", "Right", "Up", "Down")},
        )


# --- Klipper action --------------------------------------------------------


def kread(group: str, key: str) -> str:
    # Not run(): its strip() would cut spaces a user's action means to keep.
    args = ("kreadconfig6", "--file", "plasmashellrc", "--group", group, "--key", key)
    out = subprocess.run(args, check=True, capture_output=True, text=True).stdout
    return out.removesuffix("\n")


def kwrite(group: str, key: str, value: str) -> None:
    # "--" so a value that starts with "-" is not read as an option.
    run("kwriteconfig6", "--file", "plasmashellrc", "--group", group, "--key", key, "--", value)


def kdelete(group: str, key: str) -> None:
    run("kwriteconfig6", "--file", "plasmashellrc", "--group", group, "--key", key, "--delete")


def is_ours(commandline: str) -> bool:
    """True for our action's command, old or new (it once ended in %s)."""
    program = str(BIN / "clipclean")
    return commandline == program or commandline.startswith(program + " ")


def find_klipper_action(count: int) -> int:
    """Index of the clipclean action, or count if there is none."""
    return next((i for i in range(count) if is_ours(kread(f"Action_{i}/Command_0", "Commandline"))), count)


def command_count(index: int) -> int:
    return int(kread(f"Action_{index}", "Number of commands") or 0)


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
    index = find_klipper_action(count)
    group = f"Action_{index}"
    wanted = [(group, KLIPPER_ACTION), (f"{group}/Command_0", KLIPPER_COMMAND)]
    changed = index == count or any(kread(g, k) != v for g, values in wanted for k, v in values.items())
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


def delete_action(index: int) -> None:
    for c in range(max(command_count(index), 1)):
        for k in COMMAND_KEYS:
            kdelete(f"Action_{index}/Command_{c}", k)
    for k in ACTION_KEYS:
        kdelete(f"Action_{index}", k)


def copy_action(src: int, dst: int) -> None:
    """Make action dst a copy of action src (dst is cleared first)."""
    delete_action(dst)
    for k in ACTION_KEYS:
        if value := kread(f"Action_{src}", k):
            kwrite(f"Action_{dst}", k, value)
    for c in range(command_count(src)):
        for k in COMMAND_KEYS:
            if value := kread(f"Action_{src}/Command_{c}", k):
                kwrite(f"Action_{dst}/Command_{c}", k, value)


def remove_klipper_action() -> bool:
    """Delete the action. Returns True if plasmashell must reload.

    Klipper numbers its actions from 0 with no gaps, so the last action moves
    into the freed slot.
    """
    count = int(kread("General", "Number of Actions") or 0)
    index = find_klipper_action(count)
    if index == count:
        print("Klipper action: not there")
        return False
    last = count - 1
    if index != last:
        copy_action(last, index)
    delete_action(last)
    kwrite("General", "Number of Actions", str(last))
    print(f"Klipper action: removed from Action_{index}")
    return True


def remove_clipclean() -> None:
    timer = UNITS / "clipclean-rules.timer"
    if timer.exists():
        run("systemctl", "--user", "disable", "--now", timer.name)
        print("  clipclean-rules.timer disabled")
    for unit in UNIT_FILES:
        (UNITS / unit).unlink(missing_ok=True)
    run("systemctl", "--user", "daemon-reload")
    (BIN / "clipclean").unlink(missing_ok=True)
    (RULES / "data.min.json").unlink(missing_ok=True)
    if RULES.is_dir() and not any(RULES.iterdir()):
        RULES.rmdir()
    print("Removed clipclean, its rules and its timer")


def remove_all() -> None:
    print("Tiling on Meta+Alt+arrows:")
    for tile, key in TILES:
        unbind("kwin", f"Window Quick Tile {tile}", META | ALT | KEY[key], give_back_to=f"Switch Window {key}")
    print("Clean text shortcut (Meta+Shift+V):")
    unbind("plasmashell", "repeat_action", META | SHIFT | KEY["V"])
    reload = remove_klipper_action()
    remove_clipclean()
    if reload:
        print("Restarting plasmashell so Klipper drops the action...")
        run("systemctl", "--user", "restart", "plasma-plasmashell.service")
    result = subprocess.run(
        [sys.executable, "-I", str(HERE / "toshy_keys.py"), "--remove"], text=True, capture_output=True, check=False
    )
    print((result.stdout + result.stderr).strip())
    print("Tweaks removed.")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Opt-in macOS-feel extras for DraculaEJ.")
    parser.add_argument("--remove", action="store_true", help="take all the tweaks out again")
    args = parser.parse_args(argv)  # anything else exits with code 2
    if not shutil.which("busctl") or not shutil.which("kwriteconfig6"):
        print("Needs busctl and kwriteconfig6 (a KDE Plasma 6 session).", file=sys.stderr)
        return 1
    if args.remove:
        remove_all()
        return 0
    tiling()
    install_clipclean()
    reload = klipper_action()
    print("Clean text shortcut (Meta+Shift+V):")
    bind("plasmashell", "repeat_action", META | SHIFT | KEY["V"])
    if reload:
        print("Restarting plasmashell so Klipper loads the action...")
        run("systemctl", "--user", "restart", "plasma-plasmashell.service")
    result = subprocess.run(
        [sys.executable, "-I", str(HERE / "toshy_keys.py")], text=True, capture_output=True, check=False
    )
    print((result.stdout + result.stderr).strip())
    print("Tweaks applied.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
