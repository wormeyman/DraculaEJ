# DraculaEJ

A dark KDE Plasma 6 theme built on the free
[Dracula KDE theme](https://github.com/dracula/gtk/tree/master/kde) (GPL-3.0),
made to feel more like macOS: stoplight window buttons on the left, purple
folders, and a matching Konsole.

**This is an unofficial remix.** It is not made or endorsed by Dracula Theme.
Modified by Eric from `dracula/gtk` commit `71640b9`, starting 2026-10-23 and last
changed 2026-12-27; the changes are listed under "What it changes from stock Dracula"
below.

![Dolphin snapped to the left with purple folders and pink, orange and green window buttons; purple mountain wallpaper on the right, with a dock of apps and folders on the right edge](screenshots/hero.png)

![Konsole in Dracula colors running fastfetch](screenshots/konsole.png)

<sub>Wallpaper: "Mountains" from [dracula/wallpaper](https://github.com/dracula/wallpaper)
(MIT). The dock on the right is
[Punchi Dock Remastered](https://github.com/PunchiSoft/punchi-dock-remastered), a
separate Plasma widget that is not part of this theme. Screenshots come from a
throwaway demo session; see `tools/screenshot-demo/README.md`.</sub>

Every piece is named DraculaEJ (global theme `com.eric.DraculaEJ`), so it can be
installed next to the real Dracula KDE theme without clashing.

| Piece | Name |
| --- | --- |
| Global theme (look-and-feel) | `DraculaEJ` (`com.eric.DraculaEJ`) |
| Color scheme | `DraculaEJ` (from upstream's purple variant) |
| Plasma desktop theme | `DraculaEJ` |
| Window decoration | Klassy with the `DraculaEJ` preset; Aurorae `DraculaEJ` as a fallback |
| Kvantum theme | `DraculaEJ` (from upstream's `Dracula-purple`) |
| Application style | `kvantum` |
| Konsole | `DraculaEJ` profile with the official Dracula colors |
| Icons | `Tela-dracula` (installed separately, see below) |
| Cursors | `DraculaEJ-cursors` |
| Boot splash (Plymouth, optional) | `DraculaEJ` |

## What it changes from stock Dracula

| Piece | Stock Dracula | DraculaEJ |
| --- | --- | --- |
| Window decoration | Aurorae (SVG) | [Klassy](https://github.com/paulmcauley/klassy), which draws crisp buttons at 125% scale; the redrawn Aurorae buttons stay as a fallback |
| Window buttons | red / yellow / green, soft edges | 18 px circles: pink `#ff79c6` / orange `#ffb86c` / green `#50fa7b`, with x, -, + on hover and plain gray when the window is not focused |
| Button order | not set | close, minimize, maximize on the left (`XIA`), like macOS |
| Title bar | - | solid, no window borders |
| Color scheme | Dracula (gray highlights) | purple highlights (upstream's DraculaPurple) |
| Konsole | not themed | [dracula/konsole](https://github.com/dracula/konsole) colors (MIT) as the default profile |
| Icons | candy-icons | Tela-dracula, with folders recolored to `#7e57c2` |
| Launcher icon | - | white three-line menu icon, `draculaej-menu-launcher` |
| KDE Store downloads | 9 items listed | removed, so nothing is fetched |

Kept from stock, under the new names: the purple Kvantum style (slightly
see-through windows with blur), the desktop theme for panels, and the cursors.
The gray and "Solid" variants are left out.

## Install

Install Klassy first if you want the crisp buttons (`paru --sync klassy`), then:

```sh
./install.sh          # copy the files only
./install.sh --apply  # copy, then switch to it
./install.sh --tweaks # opt-in extras: tiling keys, Klipper Clean text, date keys
./uninstall.sh        # remove the files (switch to another theme first)
```

`--apply` also writes the settings a global theme can't set by itself: the
Kvantum theme, the button order (in your own `kwinrc`), Konsole's default
profile, the Aurorae button size (in `auroraerc`), and, when Klassy is
installed, the Klassy preset and the switch to Klassy. Without Klassy it uses
the Aurorae buttons.

### Window buttons (Klassy)

Aurorae draws its buttons small and then stretches them, so at 125% scale they
look soft. Klassy draws them at the screen's real resolution. Loading the preset
also writes `BorderSize=None` (no window borders) to `kwinrc`. To change the
preset, edit `tools/make_klassy_preset.py` and rebuild it from Klassy's "Eaten
Fruits" preset:

```sh
python3 tools/make_klassy_preset.py klassy/Eaten_Fruits-6.7.4.klpw klassy/DraculaEJ.klpw
```

### Purple folders (Tela-dracula)

Tela isn't bundled. Get it at the tested commit, apply the color patch, and run
its installer. Start in the DraculaEJ folder, so `DRACULAEJ` points at it:

```sh
DRACULAEJ=$PWD
git clone https://github.com/vinceliuice/Tela-icon-theme.git ~/.local/src/Tela-icon-theme
cd ~/.local/src/Tela-icon-theme
git checkout a1fffc5bfab716bd022dd228ee96fe3965cdb33d
patch --input=$DRACULAEJ/tela/install-ej.patch install.sh
./install.sh dracula
```

The patch changes one line: the dracula folder color from `#44475a` to `#7e57c2`.

Run DraculaEJ's `install.sh` after Tela's. When it finds Tela-dracula, it adds
four icon fixes:

- **Missing `@3x` folders.** Tela's installer links only the `@2x` folders. At
  scales like 225%, KDE looks for `@3x`, finds nothing, and the system tray
  shows colored app icons (clipboard, Bluetooth) instead of the white ones.
  `install.sh` links `16@3x`, `22@3x`, `24@3x`, `32@3x` and `scalable@3x` the
  same way. Restart Plasma (`systemctl --user restart plasma-plasmashell`) to
  see the change.
- **A GitHub folder icon.** Tela-dracula has `folder-github` only at 16 px. A
  folder set to it (Dolphin: Properties, then click the icon) showed a bare white
  GitHub logo at larger sizes. `install.sh` links it to Tela's own purple GitHub
  folder, so the Projects folder in the screenshot looks like the rest. It also
  links the 22 and 24 px sizes to the 16 px logo, so a Projects entry in Dolphin's
  sidebar stays a plain white icon like the others.
- **A white Toshy icon.** [Toshy](https://github.com/RedBearAK/toshy)'s tray icon
  is a rainbow tile. `icons/Tela-dracula/panel/toshy_app_icon_rainbow.svg` is
  Toshy's own command symbol without the tile, in the theme's text color.
- **A Notion Calendar icon.** Tela has none. KDE then drops the last part of
  the name and looks for `notion`, so Notion Calendar showed the same plain "N"
  as Notion itself.
  `icons/Tela-dracula/apps/notion-calendar.svg` redraws its mark (two stacked
  sheets with "31") in Tela's style, the same colors as Tela's calendar icons.

### Boot splash (Plymouth, optional)

![The boot splash asking for a disk passphrase: a moon with bats inside two thin rings, with a purple-edged box below](screenshots/boot-splash.png)

The boot splash uses the same moon, glow and turning rings as the login splash, so
starting up looks like one screen. It also shows a box for the passphrase of an
encrypted disk. `./install.sh` leaves it alone, because it needs root and rebuilds
the boot image:

```sh
sudo plymouth/install.sh                 # install it and switch to it
sudo plymouth/install.sh --remove THEME  # switch to THEME and delete this one
```

The first command prints the name of the theme you had, ready for `--remove`.
`plymouth-set-default-theme --list` shows all of them.
You need Plymouth already working: its hook in your boot image setup, and `splash`
on the kernel command line.

To see every state without restarting or using sudo, run
`tools/plymouth-preview/preview.sh OUT_DIR`. It runs the real Plymouth on an
invisible screen and saves pictures.

### Opt-in tweaks (`--tweaks`)

These aren't part of the theme. They change keyboard shortcuts and add a small
clipboard tool, so `--apply` never runs them. `./install.sh --tweaks` runs
`tweaks/apply.py`, which is safe to run again. Run it inside your Plasma
session.

- **Tiling on Meta+Alt+arrows.** KDE's Quick Tile left, right, top and bottom
  also get Meta+Alt+arrows. With [Toshy](https://github.com/RedBearAK/toshy) on
  a Mac keyboard, that is Ctrl+Opt+arrows, the same keys as Rectangle on macOS.
  KDE's own Meta+arrows stay. KWin's "Switch to Window Left/Right/Up/Down" gives
  up Meta+Alt+arrows to make room. If any other action already uses one of
  these keys, the script skips that key and says so.
- **Klipper "Clean text".** Copy something, press Meta+Shift+V (Ctrl+Shift+V
  under Toshy), and pick "Clean text". The clipboard entry is replaced by a
  plain-text copy with tracking parameters removed from links (using the
  [ClearURLs](https://github.com/ClearURLs/Rules) rules), redirect links
  unwrapped, invisible characters removed, curly quotes straightened, bullets
  turned into `- `, `mailto:` dropped from bare addresses, and whitespace
  trimmed. Affiliate tags such as Amazon's `tag=` are kept. The script is
  `tweaks/clipclean`, installed to `~/.local/bin/clipclean`. A systemd user
  timer, `clipclean-rules.timer`, downloads fresh rules each month. Adding the
  action restarts plasmashell once, because Klipper only reads its actions at
  startup.

- **Date and time keys (Toshy).** With [Toshy](https://github.com/RedBearAK/toshy)
  installed, Ctrl+Alt+Meta+Shift+D types today's date and a space
  (`2026-12-17 `), and Ctrl+Alt+Meta+Shift+S types the Unix time in seconds and
  a space (`1797503915 `). On a Mac keyboard under Toshy, that is
  Ctrl+Opt+Cmd+Shift. Both read the clock when you press them. To start a file
  name with the date in a save or print dialog, press Home, then the key. KDE's
  own shortcuts can't type text on Wayland, but Toshy can. The script,
  `tweaks/toshy_keys.py`, writes a marked block into the "user_apps" section of
  `~/.config/toshy/toshy_config.py`, which Toshy keeps when it upgrades. It
  backs up the file first, restarts Toshy, and skips this step if Toshy isn't
  installed. Run it on its own any time; `--remove` takes the keys out. To see
  or change the keys, use Toshy's tray menu > Open Config Folder and search
  `toshy_config.py` for `DraculaEJ date and time`.

To take all of them out again, run `python3 tweaks/apply.py --remove` inside your
Plasma session. It gives Meta+Alt+arrows back to KWin's "Switch to Window" actions
(unless you have put those keys on something else since), takes Meta+Shift+V off
Klipper, deletes the "Clean text" action, `~/.local/bin/clipclean`, its rules and
its timer, and removes the Toshy date and time keys. It restarts plasmashell once if
it removed the Klipper action.

Tests: `python3 -I tweaks/test_clipclean.py` (the link cases need the rules,
from `clipclean --update-rules`), `python3 -I tweaks/test_toshy_keys.py` and
`python3 -I tweaks/test_apply.py`. For lint and type checks, run `uv run ruff check`
and `uv run pyrefly check` from the repo root (settings in `pyproject.toml`).

### Launcher icon

The icon file is installed by `install.sh`. Pointing the launcher at it is a
panel setting, not a theme setting:

```sh
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript 'panels().forEach(function (p) { p.widgets("org.kde.plasma.kickoff").forEach(function (w) { w.currentConfigGroup = ["General"]; w.writeConfig("icon", "draculaej-menu-launcher"); w.reloadConfig(); }); });'
```

## Switching back

Apply any other global theme (Breeze Dark here), then remove the settings that
`install.sh --apply` wrote to your own config files. Those beat any global
theme, so a theme switch alone leaves them in place:

```sh
plasma-apply-lookandfeel --apply org.kde.breezedark.desktop
kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft --delete
kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight --delete
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library --delete
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme --delete
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSize --delete
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto --delete
kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile --delete
qdbus6 org.kde.KWin /KWin reconfigure
./uninstall.sh
```

If you pointed the launcher at `draculaej-menu-launcher`, set it back too (the
Plasma default is `start-here-kde`). If you ran `--tweaks`, run
`python3 tweaks/apply.py --remove` first, while the repo is still there.

## License

GNU GPL v3, the same as upstream Dracula KDE. See [LICENSE](LICENSE) and
[AUTHORS](AUTHORS).
