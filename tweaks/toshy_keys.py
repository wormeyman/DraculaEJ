#!/usr/bin/env python3
"""Date and time keys for Toshy (https://github.com/RedBearAK/toshy).

    python3 tweaks/toshy_keys.py            # add or update the keys
    python3 tweaks/toshy_keys.py --remove   # take them out again

Adds two keys to Toshy, which can type text on Wayland (KDE's own shortcuts
cannot):

- Ctrl+Alt+Meta+Shift+D types today's date and a space, e.g. "2026-12-17 ".
- Ctrl+Alt+Meta+Shift+S types the Unix time in seconds and a space, e.g.
  "1797503915 ".

Both read the clock when pressed. Handy at the start of a file name in a save
or print dialog: press Home, then the key.

The keys go in a marked block inside the "user_apps" section of
~/.config/toshy/toshy_config.py, which Toshy's installer keeps on upgrade. Run
again to update the block; nothing changes if it is already current. The old
file is backed up first, the new one must compile before it is written, and
Toshy's service is restarted if it is running. Skips with a note if Toshy is
not installed.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

CONFIG = Path.home() / ".config" / "toshy" / "toshy_config.py"
SLICE_START = "###  SLICE_MARK_START: user_apps  ###"
SLICE_END = "###  SLICE_MARK_END: user_apps  ###"
BEGIN = "# BEGIN DraculaEJ date and time keys (tweaks/toshy_keys.py; rerun it to update)"
END = "# END DraculaEJ date and time keys"

BLOCK = f'''{BEGIN}
def type_today():
    """Types today's date as yyyy-mm-dd plus a space, read when the key is pressed."""
    def _type_today(ctx: KeyContext):
        from datetime import date
        return [ST(date.today().isoformat() + " ")]
    return _type_today


def type_unix_time():
    """Types the Unix time in seconds plus a space, read when the key is pressed."""
    def _type_unix_time(ctx: KeyContext):
        from time import time as now
        return [ST(str(int(now())) + " ")]
    return _type_unix_time


keymap("DraculaEJ date and time (Ctrl+Alt+Meta+Shift+D/S)", {{
    # Toshy swaps the modifier keys, but all four held still give one Ctrl, one
    # Alt and one Super in GUI apps. In terminals physical Ctrl and Alt both come
    # out as Ctrl (LC and RC), so each key is listed twice.
    C("Shift-Ctrl-Alt-Super-D"):    type_today(),               # GUI apps
    C("Shift-LC-RC-Alt-D"):         type_today(),               # terminals
    C("Shift-Ctrl-Alt-Super-S"):    type_unix_time(),           # GUI apps
    C("Shift-LC-RC-Alt-S"):         type_unix_time(),           # terminals
}}, when = lambda ctx:
    cnfg.screen_has_focus and
    not ctx_app_is_remote
)
{END}
'''


def _slice(text: str) -> tuple[int, int]:
    """Start and end offsets of the user_apps section's inside."""
    start, end = text.find(SLICE_START), text.find(SLICE_END)
    if start < 0 or end < start:
        raise ValueError("no user_apps section in Toshy's config")
    return text.index("\n", start) + 1, text.rfind("\n", 0, end) + 1


def _without_block(text: str) -> str:
    begin, end = text.find(BEGIN), text.find(END)
    if begin < 0:
        return text
    if end < begin:
        raise ValueError("DraculaEJ block has a BEGIN line but no END line")
    after = text.index("\n", end) + 1
    # Also drop the blank line this script put before the block.
    if text[begin - 2 : begin] == "\n\n":
        begin -= 1
    return text[:begin] + text[after:]


def install(text: str) -> str:
    """The config with the block added at the top of the user_apps section, or updated."""
    text = _without_block(text)
    inside, _ = _slice(text)
    return text[:inside] + "\n" + BLOCK + text[inside:]


def remove(text: str) -> str:
    """The config without the block."""
    return _without_block(text)


def main(argv: list[str]) -> int:
    removing = "--remove" in argv
    if not CONFIG.exists():
        print(f"Toshy keys: skipped, no {CONFIG} (Toshy not installed)")
        return 0
    old = CONFIG.read_text(encoding="utf-8")
    try:
        new = remove(old) if removing else install(old)
    except ValueError as err:
        print(f"Toshy keys: SKIPPED, {err}", file=sys.stderr)
        return 1
    if new == old:
        print("Toshy keys:", "not there" if removing else "already set")
        return 0
    compile(new, str(CONFIG), "exec")  # raises before anything is written
    backup = CONFIG.with_name(f"{CONFIG.name}.bak-{time.strftime('%Y%m%d-%H%M%S')}")
    shutil.copy2(CONFIG, backup)
    CONFIG.write_text(new, encoding="utf-8")
    print(f"Toshy keys: {'removed' if removing else 'written'} (backup {backup.name})")
    active = subprocess.run(["systemctl", "--user", "is-active", "--quiet", "toshy-config"],
                            check=False).returncode == 0
    if active:
        subprocess.run(["systemctl", "--user", "restart", "toshy-config"], check=True)
        print("  restarted toshy-config")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
