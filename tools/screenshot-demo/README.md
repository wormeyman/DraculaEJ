# README screenshots

The screenshots in `screenshots/` come from a throwaway Plasma session that runs on
an invisible screen (`kwin_wayland --virtual`). It has its own private D-Bus, its own
home folder and generic sample files, so nothing personal can show up and the real
desktop is never touched. Two things still come from the real computer and need the
checks in step 4: the list of disks, and fastfetch's system details.

Needs: Plasma 6, Klassy, Tela-dracula installed for your user, Konsole, fastfetch,
spectacle, and ImageMagick. `layout.js` builds the top bar and dock. The wallpaper is
"Mountains" from [dracula/wallpaper](https://github.com/dracula/wallpaper) (MIT):
`second-collection/illustrations/trees-and-mountains/dracula-mnt-bd93f9.png`.

Optional: [Punchi Dock Remastered](https://github.com/PunchiSoft/punchi-dock-remastered)
(GPL-3.0), installed for your user, for the dock in the current shots. Without it,
the demo uses Plasma's own icon task manager.

Run every step from the DraculaEJ folder you want to shoot (a worktree is fine):
`REPO` below points there, so `install.sh`, the Klassy preset and the saved shots all
come from and go to that checkout.

## 1. Build the demo home

```sh
export DEMO_ROOT=$HOME/.cache/draculaej-demo     # any empty folder
REPO=$(git rev-parse --show-toplevel)
T=$REPO/tools/screenshot-demo
H=$DEMO_ROOT/home
mkdir --parents $H/{Desktop,Documents,Downloads,Music,Pictures,Projects,Public,Templates,Videos} $H/.config/fastfetch $H/.local/share/icons $H/.local/share/konsole
mkdir --parents /run/user/$(id --user)/dej && chmod 700 /run/user/$(id --user)/dej
cp $T/user-dirs.dirs $H/.config/
cp $T/fastfetch.jsonc $H/.config/fastfetch/config.jsonc
sed "s#DEMO_HOME#$H#g" $T/demo-bashrc > $H/.demo-bashrc
printf '[Desktop Entry]\nDefaultProfile=DraculaEJ.profile\n\n[MainWindow]\nMenuBar=Disabled\n' > $H/.config/konsolerc
printf '# Notes\n\nIdeas for the weekend.\n' > $H/Documents/notes.md
printf 'Milk\nBread\nCoffee\n' > $H/Documents/shopping-list.txt
printf '[Desktop Entry]\nIcon=folder-github\n' > $H/Projects/.directory
printf 'Trip ideas\n' > $H/Downloads/trip-ideas.txt
printf '# Recipe\n' > $H/Downloads/recipe.md
curl --fail --location --output $H/Pictures/mountains.png https://raw.githubusercontent.com/dracula/wallpaper/master/second-collection/illustrations/trees-and-mountains/dracula-mnt-bd93f9.png
cp $H/Pictures/mountains.png $H/Downloads/wallpaper.png
for t in Tela-dracula Tela-dracula-dark Tela-dracula-light; do cp --archive ~/.local/share/icons/$t $H/.local/share/icons/; done
```

The Tela folders are copied, not linked (about 80 MB): `install.sh` adds files to
Tela-dracula, and through a link it would write into your real copy.

For the Punchi Dock, copy the plasmoid in too:

```sh
mkdir --parents $H/.local/share/plasma/plasmoids
cp --recursive ~/.local/share/plasma/plasmoids/org.kde.plasma.punchi-dock-remastered $H/.local/share/plasma/plasmoids/
```

## 2. Start the invisible session

The runtime folder must have a short path: KDE's file workers use a socket inside
it, and a long path goes over the 108-character limit for socket names.

```sh
env --ignore-environment HOME=$H USER=$USER LOGNAME=$USER PATH=/usr/local/bin:/usr/bin:/bin \
  XDG_RUNTIME_DIR=/run/user/$(id --user)/dej XDG_CONFIG_DIRS=$H/.config/kdedefaults:/etc/xdg \
  XDG_DATA_DIRS=/usr/local/share:/usr/share XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=KDE \
  KDE_SESSION_VERSION=6 KDE_FULL_SESSION=true DEMO_ROOT=$DEMO_ROOT LANG=en_US.UTF-8 \
  dbus-run-session -- kwin_wayland --virtual --width 2048 --height 1152 --scale 1.25 \
  --no-lockscreen --xwayland --socket wayland-demo $T/session.sh &
```

2048x1152 at 125% gives 2560x1440 screenshots. `--no-lockscreen` matters: the demo's
screen locker follows your real login session, so when your real screen locks, the
demo locks too and every shot shows only the lock screen clock.

## 3. Apply DraculaEJ inside it

Do **not** run `install.sh --apply` here: it ends with `systemctl --user restart`,
which would restart the real Plasma shell. These are the same steps without it.
Write the demo's Konsole profile after `install.sh`, as below: `install.sh` copies
the plain `DraculaEJ.profile` over it, and Konsole then starts a normal shell in your
real working folder instead of the demo shell.

```sh
X=$T/in-demo.sh
$X $REPO/install.sh
sed "s#DEMO_HOME#$H#g" $T/demo.profile > $H/.local/share/konsole/DraculaEJ.profile
$X kwriteconfig6 --file $H/.config/Kvantum/kvantum.kvconfig --group General --key theme DraculaEJ
$X plasma-apply-lookandfeel --apply com.eric.DraculaEJ
$X kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft XIA
$X kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight ""
$X klassy-settings --import-preset $REPO/klassy/DraculaEJ.klpw
$X klassy-settings --load-windeco-preset DraculaEJ
$X kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.klassy
$X kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme Klassy
$X qdbus6 org.kde.KWin /KWin reconfigure
$X qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat $T/layout.js)"
$X qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(sed "s#DEMO_HOME#$H#g" $T/punchi-dock.js)"
$X plasma-apply-wallpaperimage $H/Pictures/mountains.png
$X qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript 'panels().forEach(function (p) { p.widgets("org.kde.plasma.kickoff").forEach(function (w) { w.currentConfigGroup = ["General"]; w.writeConfig("icon", "draculaej-menu-launcher"); w.reloadConfig(); }); });'
```

The layout call may time out with `NoReply`; the panels still appear. The dock
takes a few seconds to fill in. Without the Punchi Dock, run `dock-right.js` (plain
`cat`, no `sed`) in place of `punchi-dock.js`: it only moves Plasma's own dock to
the right. `punchi-dock.js` also moves it, then swaps in the Punchi Dock with three
apps, the open apps, fan folders for the demo's Downloads and Pictures, and the
recent apps, with a divider between each group. The demo home has no app history,
so the recent apps may show nothing.

## 4. Take the shots

Dolphin lists your real disks under Devices (names like "data" or your computer's
name). Start it once so it writes its places file, quit it, and hide those groups:

```sh
setsid $X dolphin $H </dev/null >/dev/null 2>&1 &
sleep 5
pkill --full "^dolphin $H$"   # only the demo's Dolphin
sed --in-place 's#<GroupState-Devices-IsHidden>false#<GroupState-Devices-IsHidden>true#; s#<GroupState-RemovableDevices-IsHidden>false#<GroupState-RemovableDevices-IsHidden>true#' $H/.local/share/user-places.xbel
```

Then:

```sh
setsid $X dolphin --select $H/Documents </dev/null >/dev/null 2>&1 &
sleep 5
$X qdbus6 org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut "Window Quick Tile Left"
$X spectacle --fullscreen --background --nonotify --output $DEMO_ROOT/hero.png

$X qdbus6 org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut "Window Minimize"
setsid $X konsole </dev/null >/dev/null 2>&1 &
sleep 4
id=$($X qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript $T/size-konsole.js size-konsole)
$X qdbus6 org.kde.KWin /Scripting/Script$id org.kde.kwin.Script.run
$X spectacle --fullscreen --background --nonotify --output $DEMO_ROOT/konsole.png
```

**Check every shot for personal data before keeping it.** fastfetch must show
`demo@draculaej`: if it shows your user name, it skipped the demo config, and it
will also print your IP address, hardware and uptime. Delete such a shot. That is
why `demo-bashrc` passes `--config` explicitly (fastfetch did not read
`$HOME/.config/fastfetch` from the demo home). fastfetch also reads your real
account's desktop settings, not the demo's: it showed the real cursor theme, so
`fastfetch.jsonc` leaves the cursor line out. The Theme, Icons and Font lines may
come from your real settings too; keep them only if they match what the demo sets. Keep the launcher closed: it shows
the account's real name. Dolphin's sidebar must not list any disks.

The demo has no mouse or keyboard, so popups such as an open Punchi Dock folder
can't be shown. Tools like `dotool` or `ydotool` type into your real desktop, not
the demo, so don't use them here.

## 5. Save and clean up

```sh
for s in hero konsole; do magick $DEMO_ROOT/$s.png -strip -define png:compression-level=9 $REPO/screenshots/$s.png; done
pkill --full "^kwin_wayland --virtual --width 2048"    # only the demo session
rm --recursive --force $DEMO_ROOT /run/user/$(id --user)/dej
```

## If the real desktop's shortcuts stop working

Always start the demo with `dbus-run-session`, as in step 2. That gives the demo its
own private D-Bus. Without it, the demo KWin joins the real desktop's D-Bus. When the
demo stops, it takes the real KWin's global shortcuts with it: Alt+Tab, Meta+arrows,
Overview and the rest go dead until you log out. This happened on 2026-12-16 with a
different project's test script.

To check, run:

```sh
busctl --user call org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component isActive
```

`b false` means KDE has turned the KWin shortcuts off. Shortcuts can also die while
this still says `b true`. On 2026-12-17 they stopped with no demo running, for a
reason still unknown, and the same fix brought them back.

### The `fix-kde-shortcuts` command

This script fixes it without logging out. It tells KDE's shortcut service that every
KWin shortcut is present again. The service then listens for those keys again. Your
saved keys in `~/.config/kglobalshortcutsrc` stay the same. It needs `python-dbus`
(Arch package name).

Save it as `~/.local/bin/fix-kde-shortcuts` and make it runnable with
`chmod u+x ~/.local/bin/fix-kde-shortcuts`. Then:

```sh
fix-kde-shortcuts --dry-run   # lists what it would touch, changes nothing
fix-kde-shortcuts             # fixes the kwin component
fix-kde-shortcuts kwin plasmashell   # or name the components to fix
```

It prints `active=` before and `active now=` after for each component.
`KDE_Keyboard_Layout_Switcher` normally stays inactive when you have only one
keyboard layout, so don't worry about that one.

```python
#!/usr/bin/env python3
"""Re-mark every KWin global shortcut as present so KDE listens for its keys again.

Use when Alt+Tab and other KWin shortcuts stop working.
Flag 2 (SetPresent) with empty keys and autoloading on keeps the saved keys,
so ~/.config/kglobalshortcutsrc is not changed.
Usage: fix-kde-shortcuts [--dry-run] [component ...]   (default component: kwin)
"""

import sys

import dbus

SET_PRESENT = 2

args = sys.argv[1:]
dry = "--dry-run" in args
components = [a for a in args if a != "--dry-run"] or ["kwin"]

bus = dbus.SessionBus()
accel = dbus.Interface(
    bus.get_object("org.kde.kglobalaccel", "/kglobalaccel"), "org.kde.KGlobalAccel"
)

for comp in components:
    obj = bus.get_object("org.kde.kglobalaccel", f"/component/{comp}")
    ci = dbus.Interface(obj, "org.kde.kglobalaccel.Component")
    props = dbus.Interface(obj, "org.freedesktop.DBus.Properties")
    friendly = str(props.Get("org.kde.kglobalaccel.Component", "friendlyName"))
    infos = ci.allShortcutInfos()
    print(f"{comp} ({friendly}): active={bool(ci.isActive())}, {len(infos)} actions")
    for info in infos:
        # KGlobalShortcutInfo: (uniqueName, friendlyName, componentUniqueName,
        # componentFriendlyName, contextUniqueName, contextFriendlyName, keys, defaultKeys)
        action_id = [comp, str(info[0]), friendly, str(info[1])]
        if dry:
            continue
        accel.setShortcutKeys(
            dbus.Array(action_id, signature="s"),
            dbus.Array([], signature="(ai)"),
            dbus.UInt32(SET_PRESENT),
        )
    print(f"{comp}: active now={bool(ci.isActive())}")
```
