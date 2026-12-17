"""Tests for tweaks/toshy_keys.py. Run: python3 -I tweaks/test_toshy_keys.py

Uses a made-up config, never the real ~/.config/toshy/toshy_config.py.
"""

import importlib.util
import re
import sys
import time
from collections.abc import Callable
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of tweaks/

spec = importlib.util.spec_from_file_location("toshy_keys", Path(__file__).resolve().parent / "toshy_keys.py")
assert spec is not None
assert spec.loader is not None
tk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tk)

CONFIG = """import os

keymap("Before", {})

###################################################################################################
###  SLICE_MARK_START: user_apps  ###  EDITS OUTSIDE THESE MARKS WILL BE LOST ON UPGRADE


keymap("User hardware keys", {
}, when = lambda ctx: True)

###  SLICE_MARK_END: user_apps  ###  EDITS OUTSIDE THESE MARKS WILL BE LOST ON UPGRADE
###################################################################################################

keymap("After", {})
"""

failures: list[str] = []


def check(name: str, ok: bool) -> None:
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        failures.append(name)


once = tk.install(CONFIG)
inside = once[once.index(tk.SLICE_START) : once.index(tk.SLICE_END)]
check("block lands inside the user_apps section", tk.BEGIN in inside and tk.END in inside)
check("user's own keymaps stay", 'keymap("User hardware keys"' in inside)
check("block goes before the user's keymaps", inside.index(tk.END) < inside.index("User hardware keys"))
check("running again changes nothing", tk.install(once) == once)
check("only one copy", once.count(tk.BEGIN) == 1)

stale = once.replace('C("Shift-LC-RC-Alt-S")', 'C("Shift-LC-RC-Alt-X")')
check("an old block is replaced", tk.install(stale) == once)
check("remove gives back the original", tk.remove(once) == CONFIG)
check("remove without a block changes nothing", tk.remove(CONFIG) == CONFIG)

try:
    tk.install("keymap('No slice', {})\n")
    check("no user_apps section is refused", False)
except ValueError:
    check("no user_apps section is refused", True)

compile(once, "toshy_config.py", "exec")
check("the result compiles", True)

# Run the block with stand-ins for Toshy's names, then press each key.
Typed = list[tuple[str, str]]
keymaps: dict[str, dict[str, Callable[[object], Typed]]] = {}


def st(text: str) -> tuple[str, str]:
    return ("ST", text)


def combo(keys: str) -> str:
    return keys


def keymap(name: str, mappings: dict[str, Callable[[object], Typed]], when: object = None) -> None:  # noqa: ARG001 - Toshy's signature
    keymaps[name] = mappings


ns = {
    "KeyContext": object,
    "ST": st,
    "C": combo,
    "keymap": keymap,
    "cnfg": None,
    "ctx_app_is_remote": False,
}
exec(tk.BLOCK, ns)  # noqa: S102 - runs the generated block against the stand-ins above
(mappings,) = keymaps.values()
check("D and S, each for GUI apps and terminals",
      sorted(mappings) == ["Shift-Ctrl-Alt-Super-D", "Shift-Ctrl-Alt-Super-S",
                           "Shift-LC-RC-Alt-D", "Shift-LC-RC-Alt-S"])
check("D types today's date and a space",
      mappings["Shift-Ctrl-Alt-Super-D"](None) == [("ST", date.today().isoformat() + " ")])
before = int(time.time())
[(_, typed)] = mappings["Shift-LC-RC-Alt-S"](None)
check("S types the Unix time in seconds and a space",
      re.fullmatch(r"\d{10} ", typed) is not None and before <= int(typed) <= int(time.time()))

print(f"{len(failures)} failed" if failures else "all passed")
sys.exit(1 if failures else 0)
