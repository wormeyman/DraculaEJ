"""Tests for the --remove side of tweaks/apply.py. Run: python3 -I tweaks/test_apply.py

Uses stand-ins for plasmashellrc and kglobalaccel, never the real ones: nothing
here runs kwriteconfig6, busctl or systemctl.
"""

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of tweaks/

spec = importlib.util.spec_from_file_location("apply", Path(__file__).resolve().parent / "apply.py")
assert spec is not None
assert spec.loader is not None
ap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ap)

failures: list[str] = []


def check(name: str, ok: bool) -> None:
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        failures.append(name)


# --- plasmashellrc stand-in ------------------------------------------------

Config = dict[tuple[str, str], str]
rc: Config = {}


def kread(group: str, key: str) -> str:
    return rc.get((group, key), "")


def kwrite(group: str, key: str, value: str) -> None:
    rc[(group, key)] = value


def kdelete(group: str, key: str) -> None:
    rc.pop((group, key), None)


vars(ap).update(kread=kread, kwrite=kwrite, kdelete=kdelete)


def other_action(index: int, name: str, commands: int) -> Config:
    """A user's own Klipper action, the way Klipper saves it."""
    action: Config = {
        (f"Action_{index}", "Description"): name,
        (f"Action_{index}", "Regexp"): "^https?://",
        (f"Action_{index}", "Automatic"): "true",
        (f"Action_{index}", "Number of commands"): str(commands),
    }
    for c in range(commands):
        group = f"Action_{index}/Command_{c}"
        action |= {
            (group, "Commandline"): f"{name}-{c} %s",
            (group, "Description"): f"{name} {c}",
            (group, "Enabled"): "true",
            (group, "Icon"): "",
            (group, "Output"): "0",
        }
    return action


def filled(config: Config) -> Config:
    """Without empty values: kreadconfig6 reads a missing key and an empty one the same."""
    return {k: v for k, v in config.items() if v}


def renumbered(action: Config, src: int, dst: int) -> Config:
    return {(g.replace(f"Action_{src}", f"Action_{dst}", 1), k): v for (g, k), v in action.items()}


def install_ours() -> None:
    """What the install side writes, through the real klipper_action()."""
    assert ap.klipper_action()


# Only our action: everything goes, the count drops to 0.
rc.clear()
install_ours()
check("remove returns True when it removed something", ap.remove_klipper_action())
check("only action: nothing left but the count", rc == {("General", "Number of Actions"): "0"})
check("second remove finds nothing", not ap.remove_klipper_action())

# Ours last: the user's action stays where it is.
rc.clear()
first = other_action(0, "browser", 2)
rc |= first
rc[("General", "Number of Actions")] = "1"
install_ours()
check("ours added as Action_1", "clipclean" in kread("Action_1/Command_0", "Commandline"))
ap.remove_klipper_action()
check("ours last: the user's action is untouched", rc == first | {("General", "Number of Actions"): "1"})

# Ours in the middle: the last action moves into its slot, commands and all.
rc.clear()
rc |= other_action(0, "browser", 1)
rc[("General", "Number of Actions")] = "1"
install_ours()
last = other_action(2, "player", 3)
rc |= last
rc[("General", "Number of Actions")] = "3"
ap.remove_klipper_action()
want = other_action(0, "browser", 1) | renumbered(last, 2, 1) | {("General", "Number of Actions"): "2"}
check("ours in the middle: last action moved into the gap", filled(rc) == filled(want))
check("no clipclean left", not any("clipclean" in v for v in rc.values()))

# A user's own action that only mentions clipclean is not ours.
rc.clear()
theirs = other_action(0, "browser", 1) | {("Action_0/Command_0", "Commandline"): "clipclean-gui %s"}
rc |= theirs
rc[("General", "Number of Actions")] = "1"
check("a user's clipclean-gui action is not ours", not ap.remove_klipper_action())
check("and it is left alone", rc == theirs | {("General", "Number of Actions"): "1"})

# The old install ran "clipclean %s"; remove still finds it.
rc.clear()
install_ours()
rc[("Action_0/Command_0", "Commandline")] = f"{ap.BIN / 'clipclean'} %s"
check("the old %s action is still ours", ap.remove_klipper_action())

# --- arguments -------------------------------------------------------------


def exit_code(argv: list[str]) -> object:
    try:
        ap.main(argv)
    except SystemExit as e:
        return e.code
    return None


vars(ap).update(tiling=lambda: failures.append("tiling ran"), remove_all=lambda: failures.append("remove_all ran"))
for bad in (["-r"], ["--remvoe"], ["remove"]):
    check(f"{bad[0]} is refused with code 2", exit_code(bad) == 2)

# --- kglobalaccel stand-in -------------------------------------------------

keys: dict[tuple[str, str], list[int]] = {}


def keys_of(component: str, action: str) -> list[int]:
    return list(keys.get((component, action), []))


def set_keys(component: str, action: str, new: list[int]) -> None:
    keys[(component, action)] = list(new)


def owner_of(key: int) -> tuple[str, str] | None:
    return next((owner for owner, ks in keys.items() if key in ks), None)


vars(ap).update(keys_of=keys_of, set_keys=set_keys, owner_of=owner_of)

META_ALT_LEFT = ap.META | ap.ALT | ap.KEY["Left"]
META_LEFT = ap.META | ap.KEY["Left"]

# Install takes the key from Switch Window Left; remove gives it back.
keys.clear()
keys[("kwin", "Window Quick Tile Left")] = [META_LEFT]
keys[("kwin", "Switch Window Left")] = [META_ALT_LEFT]
ap.bind("kwin", "Window Quick Tile Left", META_ALT_LEFT, may_take_from={"Switch Window Left"})
check(
    "bind moved the key",
    keys_of("kwin", "Window Quick Tile Left") == [META_LEFT, META_ALT_LEFT]
    and keys_of("kwin", "Switch Window Left") == [],
)
ap.unbind("kwin", "Window Quick Tile Left", META_ALT_LEFT, give_back_to="Switch Window Left")
check("unbind keeps KDE's own key", keys_of("kwin", "Window Quick Tile Left") == [META_LEFT])
check("unbind gives the key back", keys_of("kwin", "Switch Window Left") == [META_ALT_LEFT])

# If the user has since put the key on something else, it is not given back.
keys.clear()
keys[("kwin", "Switch Window Left")] = []
keys[("kwin", "Some Other Action")] = [META_ALT_LEFT]
ap.unbind("kwin", "Window Quick Tile Left", META_ALT_LEFT, give_back_to="Switch Window Left")
check(
    "a key in use elsewhere is not given back",
    keys_of("kwin", "Switch Window Left") == [] and keys_of("kwin", "Some Other Action") == [META_ALT_LEFT],
)

# With no earlier apply, Quick Tile never held the key, so nothing is given out.
keys.clear()
keys[("kwin", "Window Quick Tile Left")] = [META_LEFT]
keys[("kwin", "Switch Window Left")] = []
ap.unbind("kwin", "Window Quick Tile Left", META_ALT_LEFT, give_back_to="Switch Window Left")
check(
    "a key Quick Tile never held is not handed out",
    keys_of("kwin", "Switch Window Left") == [] and keys_of("kwin", "Window Quick Tile Left") == [META_LEFT],
)

print(f"\n{len(failures)} failed" if failures else "\nall passed")
sys.exit(1 if failures else 0)
