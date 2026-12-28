# CLAUDE.md - DraculaEJ

Working notes for picking this up in a fresh session.

## What this is

A dark KDE Plasma 6 theme built from the free Dracula KDE theme (`dracula/gtk`,
`kde/` folder, GPL-3.0) and tuned to feel like macOS. It is an unofficial remix,
not made or endorsed by Dracula Theme.

Use only the free, GPL/MIT-licensed Dracula sources. Do not copy anything from
Dracula PRO; its license forbids adapting it.

## Current state (2026-12-27)

- Every piece is named DraculaEJ: look-and-feel `com.eric.DraculaEJ`, color
  scheme / desktop theme / Kvantum / Aurorae `DraculaEJ`, cursors
  `DraculaEJ-cursors`, auroraerc `[DraculaEJ]`, Konsole profile
  `DraculaEJ.profile`. Only the used upstream variants are kept (purple colors,
  see-through purple Kvantum, regular desktop theme); the gray and Solid
  variants can come back from the upstream pin.
- **Upstream pins:** dracula/gtk `71640b9456110f3bac2130d0b387a3154a9fb4d2`,
  Tela `a1fffc5bfab716bd022dd228ee96fe3965cdb33d`, dracula/konsole `d525667`.
- **README screenshots** (`screenshots/`) come from an invisible demo session;
  `tools/screenshot-demo/README.md` has every step and the no-personal-data
  checks.
- Since 1.0: tray fixes for Tela at 225% (11-03), opt-in `tweaks/` with an
  `apply.py --remove` undo (12-15, 12-17), the Klassy preset rebuilt for 6.7.4
  (12-17), and ruff plus Pyrefly strict checks in `pyproject.toml` (12-17).
- Boot splash for Plymouth added in `plymouth/` (12-27), with its own root
  installer. `install.sh` never touches it.
- A security review before publishing (2026-10-23) found no vulnerabilities:
  no secrets, no active SVG content, the scripts delete only fixed DraculaEJ
  paths, and all symlinks are relative and stay inside the repo.

## Design decisions

| Topic | Decision |
| --- | --- |
| Scope | KDE only: Plasma, KWin, Qt apps, Konsole |
| Launcher | Plasma 6 Kickoff (not the old tabbed one in Dracula's screenshot) |
| Variant | Purple highlights (upstream `DraculaPurple`), see-through Kvantum (upstream `Dracula-purple`) |
| Konsole | Official `dracula/konsole` colors as profile `DraculaEJ`, set as default by `--apply`; font left to the user |
| Buttons | Left, macOS order `XIA` |
| Button colors | Pink `#ff79c6` / orange `#ffb86c` / green `#50fa7b` |
| Decoration | **Klassy** with preset `klassy/DraculaEJ.klpw`; `IconSize=Small` = 18 px circles at 125% (VerySmall 16 px, Medium 25 px); solid title bar; unfocused = plain gray, symbols on hover |
| Fallback | Aurorae `DraculaEJ` with buttons redrawn by `tools/make_buttons.py`, `ButtonSize=2` |
| Folders | Tela-dracula recolored `#44475a` -> `#7e57c2` |
| Launcher icon | White 3-line hamburger (theme text color), loaded **by name** |
| Screenshots | Dolphin snapped left + "Mountains" wallpaper (`dracula/wallpaper`, MIT); Konsole with generic fastfetch (`demo@draculaej`); Punchi Dock Remastered on the right (apps, open apps, Downloads and Pictures fan folders, recent apps, dividers between; `punchi-dock.js` since 2026-12-17, shots not yet retaken) |

## Changes from upstream, file by file

- **Names:** every folder, file and internal name renamed from Dracula to
  DraculaEJ. Metadata keeps EliverLara as an author and adds "Eric" with no
  email.
- `aurorae/themes/DraculaEJ/{close,minimize,maximize,restore}.svg`: replaced by
  `tools/make_buttons.py` output. Upstream copies are in
  `tools/stock-buttons-71640b9/`. `DraculaEJrc` is upstream's `Dracularc`,
  unchanged (`LeftButtons=XIA`, `ButtonWidth/Height=13`).
- `plasma/look-and-feel/com.eric.DraculaEJ/contents/defaults`: DraculaEJ names,
  icons `Tela-dracula`, Aurorae as the decoration (works without Klassy), plus
  `ButtonsOnLeft=XIA` / `ButtonsOnRight=` (which a user `kwinrc` overrides
  anyway - see below). Based on upstream's `Plasma6/Dracula`; the older
  non-Plasma6 one has Plasma 5 QML lock and logout screens.
- `plasma/look-and-feel/com.eric.DraculaEJ/metadata.json`: rewritten;
  upstream's `X-KPackage-Dependencies` (9 KDE Store items, two unknown
  plasmoids among them) removed so nothing gets downloaded.
- `konsole/`: `Dracula.colorscheme` from `dracula/konsole` with its license,
  and a minimal `DraculaEJ.profile` (colors only).
- `icons/hicolor/22x22/actions/draculaej-menu-launcher.svg`: new.

## Findings - do not re-derive

- **Tray icons at 225% (found on hammond, 2026-11-03).** Tela's `install.sh`
  creates `16@2x`...`scalable@2x` links but not the `@3x` folders its
  `index.theme` lists. At 225% KDE looks up `@3x`, misses, and falls back to the
  colored `scalable/apps` icons, so the tray's clipboard and Bluetooth icons
  were colored. `install.sh` now adds the `@3x` links. Plasma only picks them up
  after `systemctl --user restart plasma-plasmashell`. The white Toshy icon
  (`icons/Tela-dracula/panel/`) is path `st0` from Toshy's
  `toshy_app_icon_rainbow.svg` (Toshy is GPL-3.0) with `ColorScheme-Text`.
  Apps that send a file path or pixmap (Handy, Bitwarden) can't be recolored.
- **`folder-github` at large sizes (2026-12-17).** Tela has `folder-github.svg`
  only in `16/places`; `scalable/places` has just the colored variants
  (`default-folder-github.svg` and so on). A folder with `Icon=folder-github`
  (Eric's `~/Projects`) fell back to a bare white GitHub logo in Dolphin.
  `install.sh` links `scalable/places/folder-github.svg` to
  `default-folder-github.svg`, which the color patch makes Dracula purple.
  Dolphin's sidebar draws places at 22 or 24 px (Tela has white `22/places` and
  `24/places` icons for the standard folders), so the scalable purple folder won
  there too; `install.sh` links `22` and `24/places/folder-github.svg` to the
  16 px white logo. Tela's `symbolic/` folder made no difference. A sidebar entry
  needs the plain name: Eric's bookmark used `purple-folder-github`, which exists
  only as a color icon (fixed in his `user-places.xbel` on 2026-12-17).

- **Notion Calendar icon (2026-12-18).** The `notion-calendar-ej` package
  installs only `hicolor/256x256/apps/notion-calendar.png` (black and white), and
  Tela has `notion.svg` but no `notion-calendar`. KDE's lookup drops the last
  dash part before trying hicolor, so the app got Tela's plain Notion "N"
  (`kiconfinder6 notion-calendar` shows which file wins). `install.sh` copies
  `icons/Tela-dracula/apps/notion-calendar.svg` into Tela-dracula's
  `scalable/apps`, which wins over hicolor. It is four shapes: back sheet
  `#b3b3b3`, front sheet `#f2f2f2`, a top band at 10% black, and "31" in `#333`
  as outlines from Noto Sans Bold (made once with fonttools, so no font is
  needed and the repo's Python stays standard-library only). Edit it by hand.

- **Opt-in tweaks (`tweaks/`, added 2026-12-15).** Klipper actions live in
  `~/.config/plasmashellrc` (`[General] Number of Actions`, `[Action_N]`,
  `[Action_N/Command_0]`; `Output=1` replaces the clipboard entry), not
  `klipperrc`, and load only when plasmashell starts. Klipper shell-quotes `%s`
  (`KMacroExpander::expandMacrosShellQuote`). Its "Trim whitespace" setting only
  trims text passed to actions, never the clipboard. Global shortcuts are set
  live with `busctl --user call org.kde.kglobalaccel /kglobalaccel
  org.kde.KGlobalAccel setForeignShortcutKeys 'asa(ai)' ...` (Qt key codes:
  Meta 0x10000000, Alt 0x08000000, Shift 0x02000000); kglobalaccel saves
  `kglobalshortcutsrc` itself a moment later. `action i <code>` tells who owns a
  key. KWin offers `ext_data_control_v1`, so `wl-paste --watch` would also work
  for a background cleaner later.

- **Toshy keys that type text (added 2026-12-17).** KDE global shortcuts can
  run a command but can't type on Wayland, and neither ydotool nor wtype is
  installed on hammond. Toshy can: in its config, `ST("...")`
  types a string. A plain `ST(...)` is built when the config loads, so a value
  that must be read on each press (the date) goes in a function that takes
  `ctx` and returns `[ST(...)]`, the shape of Toshy's own `macro_tester()`.
  Edits survive Toshy upgrades only between the `SLICE_MARK_START: user_apps`
  and `SLICE_MARK_END` lines. Restart with `systemctl --user restart
  toshy-config`. Toshy's modmap swaps the modifier keys before keymaps match.
  The lock-screen keys in hammond's user section show how: Mac Ctrl+Cmd+Q is
  `Super-RC-Q` in GUI apps and `LC-RC-Q` in terminals. So a combo of all four
  modifiers is listed twice,
  `Shift-Ctrl-Alt-Super-X` (generic `Ctrl` matches either side) for GUI apps and
  `Shift-LC-RC-Alt-X` for terminals. Toshy's Preferences app does not list
  custom keys; they live only in `toshy_config.py`. Eric pressed both keys on
  hammond on 2026-12-17, and both worked.

- **Boot splash (`plymouth/`, added 2026-12-27).** The official
  `dracula/plymouth` has no password callback, so an encrypted disk's prompt
  never shows; that is why this one is written from scratch around `Splash.qml`.
  Keep `SetDisplayPasswordFunction` working and check it with
  `tools/plymouth-preview/preview.sh` after every change. The boot image needs
  a label plugin and a font (the Arch hook adds both): without them plymouthd
  itself crashes, whatever the theme. `plymouth-set-default-theme
  --rebuild-initrd` calls `limine-mkinitcpio` or `mkinitcpio`, whichever is there.
  Preview quirks: plymouthd needs a real pty for `--tty`, Xvfb needs
  `-extension RANDR` (or GTK sees 1280x1024), and with no window manager the
  splash window must be given focus by hand. The preview masks `label-pango.so`,
  because the boot image only has `label-freetype.so`. It also
  sets `XDG_CACHE_HOME`, because the sandbox can write to the real home: a test
  that hid `/usr/share/fonts` left a bad entry in `~/.cache/fontconfig`,
  and an Electron app lost all its text (2026-12-27).

- **Button order lives in the user's `kwinrc`.** `~/.config/kwinrc`
  `[org.kde.kdecoration2]` `ButtonsOnLeft`/`ButtonsOnRight` beat kdedefaults,
  so a global theme can't change them once set. Write them with
  `kwriteconfig6 --notify`. Without `--notify`, Plasma does not copy the order to
  GTK (`gtk-decoration-layout` in `gtk-3.0`/`gtk-4.0` `settings.ini`,
  xsettingsd, gsettings), and GTK apps that draw their own title bar (Firefox,
  GTK terminals) keep the old side. They draw their own buttons, so those stay
  gray, not Dracula colors.
- **Aurorae button size** is `~/.config/auroraerc`, group = theme name
  (`[DraculaEJ]`), key `ButtonSize`. Same as the size menu under the theme's
  pencil icon in System Settings > Window Decorations. 2 looked right; 3 and 4
  too big. The number-to-size mapping was not worked out.
- **Aurorae button SVGs** need elements `active-center`, `hover-center`,
  `pressed-center`, `inactive-center`, `deactivated-center`. KWin scales each
  element's bounding box to the button, so `make_buttons.py` puts an invisible
  16x16 square in each group to keep the circle (r 7 + 0.5 edge) round and
  unclipped. `qdbus6 org.kde.KWin /KWin reconfigure` picks up new SVGs.
- **Why stock buttons looked soft:** each circle sat on a darker copy offset by
  a fraction, which showed as a muddy fringe at ~19 px. At 125% scale the
  buttons also start at fractional positions, which softens any design a bit.
- **Aurorae can't be crisp at 125%.** Both `org.kde.kwin.aurorae` and `.v2`
  render buttons at logical size and stretch them: a ~2 px soft edge versus a
  1 px edge when the same SVG is rendered at full resolution. Native
  decorations (Klassy, Breeze) don't have this problem.
- **Klassy notes.** Config `~/.config/klassy/klassyrc`; presets
  `~/.config/klassy/windecopresetsrc`. `klassy-settings --import-preset FILE`
  then `--load-windeco-preset NAME` (re-importing the same name replaces it);
  loading also generates `klassy`/`klassy-dark` icon themes (unused) and writes
  `BorderSize=None` + `BorderSizeAuto=false` to `kwinrc`. Switch KWin with user
  `kwinrc` `library=org.kde.klassy`, `theme=Klassy`. Per-button colors are JSON
  in `ButtonOverrideColors{Active,Inactive}{Close,Minimize,Maximize}`: state
  keys `{Icon,Background,Outline}{Normal,Hover,Press}`, values `[R,G,B]` or
  `[opacity%,R,G,B]` (format read from `libbreezecommon/decorationbuttoncolors.cpp`).
  Circle size follows `IconSize`.
- **Klassy 6.7.4 renamed its setting values (found 2026-12-17).** `ShapeSmallCircle`
  became `SmallCircle`, `IconSmall` became `Small`, `StyleArk` became `Ark`, and
  so on (`migratePre674()` in `kdecoration/breezesettingsprovider.cpp`).
  `--import-preset` refuses a `.klpw` whose `version=` is not the exact running
  Klassy version, and `--force-import-invalid-version` copies old values
  verbatim, so rebuild the preset from the new Eaten Fruits on each Klassy
  release. Pass it an absolute path: a relative one reads "Invalid Klassy Preset
  file". The upgrade broke the live buttons because KWin keeps the old plugin
  loaded until the next login, while the new `klassy-settings` had already
  rewritten `klassyrc` in the new names. The old plugin did not know them and
  drew large full-height rectangles instead. A logout and login fixes it. Test
  imports with `XDG_CONFIG_HOME=<scratch> QT_QPA_PLATFORM=offscreen
  klassy-settings ...` to leave the live config alone.
- **GTK apps draw their own gray buttons** (client-side title bars): gray
  circles with symbols always shown. Don't mistake them for Klassy's unfocused
  buttons.
- **Launcher icon must be loaded by name.** By file path, Plasma tinted it with
  the panel text color but cached it by path: changing the file's color did
  nothing until the file was renamed, and deleting `~/.cache/icon-cache.kcache`
  didn't help. A name in `~/.local/share/icons/hicolor/22x22/actions/` showed "?"
  until `kbuildsycoca6` and an icon-changed signal
  (`dbus-send --session --type=signal /KIconLoader org.kde.KIconLoader.iconChanged int32:0`).
- **Folder color:** Tela-dracula paints the folder body with its install
  script's `theme_color` and a back tab with `#bd93f9`. Change `theme_color`
  and re-run `install.sh dracula` (`tela/install-ej.patch`).
- **A transparent window can block the launcher.** If clicks on the top-left
  launcher do nothing, look for an unmanaged `xembedsniproxy` window over the
  corner: an app using the old X11 tray (an XWayland Electron app, for example)
  gets a hidden 26 px container there. `tools/list-corner.js` (a KWin script;
  output in `journalctl --user`) lists what covers the corner. Running that app
  natively on Wayland removes it.
- **`kreadconfig6` needs the session's `XDG_CONFIG_DIRS`** to see the
  kdedefaults layer; from a shell without it, every theme key reads blank:
  `export XDG_CONFIG_DIRS=$(tr '\0' '\n' < /proc/$(pgrep -x plasmashell)/environ | sed -n 's/^XDG_CONFIG_DIRS=//p')`.
- **Raising a window from a shell** doesn't work on Wayland. A KWin script can
  (`workspace.activeWindow = w`); put focus back afterwards.
- **Screenshots:** `spectacle --fullscreen --background --nonotify --output <file>`. Measure colors with
  `magick <file> -crop WxH+X+Y -format "%c" histogram:info:-`.

## Tools

| File | What it does |
| --- | --- |
| `tools/make_buttons.py OUT_DIR` | Writes the 4 Aurorae button SVGs (fallback; colors at the top) |
| `tools/make_klassy_preset.py BASE.klpw OUT.klpw` | Builds the Klassy preset from Eaten Fruits (colors and sizes at the top) |
| `tools/buttons_preview.py OUT.png` | Mockup of title-bar button color options |
| `tools/folder_preview.py ICON_DIR OUT.png` | Folder icons in candidate colors |
| `tools/lighten.py FG BG TARGET` | Lightens a color, same hue, to a contrast ratio |
| `tools/measure_buttons.py SHOT X Y W H` | Size and center color of each button in a screenshot |
| `tools/make_plymouth_images.py OUT_DIR` | Makes the boot splash PNGs from the login splash art (run with `plymouth/DraculaEJ`) |
| `tools/plymouth-preview/preview.sh OUT_DIR [WxH]` | Pictures of the boot splash in 9 states, no sudo or restart; fails if the passphrase prompt does not return what was typed |
| `tools/list-corner.js` | KWin script: lists windows covering the top-left corner |
| `tweaks/apply.py` | Opt-in extras, run by `install.sh --tweaks` (tiling keys, Klipper Clean text, Toshy date and time keys); `--remove` takes them all out; tests in `tweaks/test_apply.py` |
| `tweaks/clipclean-rules.{service,timer}` | Monthly ClearURLs rules update, installed and enabled by `apply.py` |
| `tweaks/clipclean` | Clipboard text cleaner used by the Klipper action; tests in `tweaks/test_clipclean.py` |
| `tweaks/toshy_keys.py` | Date (Ctrl+Alt+Meta+Shift+D) and Unix time (Ctrl+Alt+Meta+Shift+S) keys in Toshy's config; `--remove`; tests in `tweaks/test_toshy_keys.py` |
| `tools/screenshot-demo/` | Invisible demo session for README screenshots (steps in its README); `punchi-dock.js` puts Punchi Dock in it |
| `pyproject.toml` | Lint and type-check settings for the Python in `tools/` and `tweaks/`. From the repo root, run `uv run ruff check` and `uv run pyrefly check`; the first run puts both tools in a local `.venv`. Both should report no errors |

## Demo-session findings (screenshots)

- `kwin_wayland --virtual --width 2048 --height 1152 --scale 1.25` renders to
  an invisible screen; `spectacle --fullscreen --background --nonotify` inside it
  gives 2560x1440 shots.
  Run it under `dbus-run-session` with `env --ignore-environment` and a demo HOME.
  Never drop `dbus-run-session`: a nested KWin on the real session bus turns off
  the real desktop's KWin shortcuts when it exits (seen 2026-12-16 from another
  project's script). Check with `busctl --user call org.kde.kglobalaccel
  /component/kwin org.kde.kglobalaccel.Component isActive`. The no-logout fix
  is the `fix-kde-shortcuts` script in `tools/screenshot-demo/README.md`.
- `XDG_RUNTIME_DIR` must be a short path (`/run/user/<uid>/dej`): a long one put
  KIO's worker socket over the 108-character limit ("Can not create a socket
  for launching a KIO worker").
- Never run `install.sh --apply` inside the demo: its `systemctl --user restart`
  would restart the real Plasma shell. The real plasmashell may also run as
  `/usr/bin/plasmashell --no-respawn`, so stop the demo only via its
  `kwin_wayland --virtual` process.
- fastfetch ignored `$HOME/.config/fastfetch` from the demo HOME and printed the
  real user, LAN IP, hardware and uptime. Always pass `--config` explicitly and
  check every shot. It also reads the real account's desktop settings (even with
  `XDG_CONFIG_HOME` set): on 2026-12-17 it showed Eric's real WhiteSur cursor, so
  the demo config has no `cursor` module.
- **Write the demo's Konsole profile after `install.sh`.** `install.sh` copies the
  plain `DraculaEJ.profile` over the demo one, and Konsole then started fish in the
  real working folder (`/home/eric/Projects/DraculaEJ` showed in the shot).
- **Pass `--no-lockscreen` (found 2026-12-17).** The demo's screen locker asks
  logind about the session it runs in, which is the real one. When the real
  screen locked (`loginctl show-session <id> -p LockedHint` = yes), every demo
  shot showed only the lock screen clock. `Autolock=false` in the demo's
  `kscreenlockerrc` did not help.
- **Dolphin lists the real disks** (udisks on the system bus) under Devices,
  including names like `hammond-data`. Hide the Devices and RemovableDevices
  groups in the demo's `~/.local/share/user-places.xbel` (`GroupState-...-IsHidden`).
- **Copy Tela-dracula into the demo, don't link it.** `install.sh` adds the `@3x`
  links and the Toshy icon to Tela-dracula and rebuilds its icon cache, so a link
  made it write into the real copy.
- **No input in the demo.** `dotool` and `ydotool` use uinput, which goes to the
  real desktop's libinput, never to `kwin_wayland --virtual`. Popups that need a
  click (an open Punchi Dock folder) can't be shot this way.
- **Punchi Dock** is pure QML in `~/.local/share/plasma/plasmoids/`, so copying
  that folder into the demo home is enough. Its items are one JSON string,
  `dockItemsJson`, in the applet's `[General]` config.

## Environment it was built on

CachyOS, Plasma 6.8.1 on Wayland, 2560x1440 at 125% scale, Kvantum 1.1.8,
Klassy 6.7.4. Still checked on Plasma 6.8.4, Kvantum 1.1.9 and Klassy 6.7.4
(2026-12-17, screenshots retaken). The panel background under DraculaEJ measures `#1E1F29`.
