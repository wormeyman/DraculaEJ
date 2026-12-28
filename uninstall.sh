#!/bin/bash
# Remove the DraculaEJ pieces. Switch to another global theme first (for example
# Breeze Dark in System Settings); this script does not change the active theme.

NAME=DraculaEJ
LNF_ID=com.eric.DraculaEJ

rm --recursive --force "$HOME/.local/share/aurorae/themes/$NAME"
rm --force "$HOME/.local/share/color-schemes/$NAME.colors"
rm --recursive --force "$HOME/.local/share/plasma/desktoptheme/$NAME"
rm --recursive --force "$HOME/.local/share/plasma/look-and-feel/$LNF_ID"
rm --recursive --force "$HOME/.config/Kvantum/$NAME"
rm --recursive --force "$HOME/.local/share/icons/$NAME-cursors"
rm --force "$HOME/.local/share/icons/hicolor/22x22/actions/draculaej-menu-launcher.svg"
rm --force "$HOME/.local/share/konsole/Dracula.colorscheme" "$HOME/.local/share/konsole/$NAME.profile"
# The @3x and folder-github links install.sh added to Tela-dracula stay: they
# only fix Tela itself.
TELA_DIR="$HOME/.local/share/icons/Tela-dracula"
if [[ -d "$TELA_DIR" ]]; then
  for size in 16 22 24; do rm --force "$TELA_DIR/$size/panel/toshy_app_icon_rainbow.svg"; done
  rm --force "$TELA_DIR/scalable/apps/notion-calendar.svg"
  gtk-update-icon-cache --force --quiet "$TELA_DIR" || true
fi

echo "DraculaEJ removed."
if [[ -d "/usr/share/plymouth/themes/$NAME" ]]; then
  echo "The boot splash is still installed. To remove it: sudo $(dirname "$0")/plymouth/install.sh --remove THEME"
  echo "THEME is the splash to use instead. To list them: plymouth-set-default-theme --list"
fi
echo "If you ran ./install.sh --tweaks, also run: python3 $(dirname "$0")/tweaks/apply.py --remove"
