#!/bin/bash
# Install the DraculaEJ boot splash and rebuild the boot image. Run with sudo.
#
#   sudo plymouth/install.sh                 install and switch to it
#   sudo plymouth/install.sh --remove THEME  switch to THEME, then delete it

set -e

NAME=DraculaEJ
SRC_DIR=$(cd "$(dirname "$0")" && pwd)
DEST=/usr/share/plymouth/themes/$NAME

if [[ $EUID -ne 0 ]]; then
  echo "This changes the boot image, so run it with sudo." >&2
  exit 1
fi

PREVIOUS=$(plymouth-set-default-theme)

# Switch theme and rebuild the boot image; on failure put the old name back.
switch_to() {
  if ! plymouth-set-default-theme --rebuild-initrd "$1"; then
    plymouth-set-default-theme "$PREVIOUS" || true
    echo "The boot image was not rebuilt. Fix the error above before you restart." >&2
    exit 1
  fi
}

case "$1" in
  "")
    install --directory --mode=755 "$DEST"
    install --mode=644 "$SRC_DIR/$NAME/"* "$DEST"
    switch_to "$NAME"
    echo "Installed. You will see it at the next restart."
    if [[ "$PREVIOUS" != "$NAME" ]]; then
      echo "To go back: sudo $SRC_DIR/install.sh --remove $PREVIOUS"
    fi
    ;;
  --remove)
    if [[ -z "$2" || "$2" == "$NAME" ]]; then
      echo "Name the theme to switch to, for example: --remove bgrt" >&2
      echo "To list them: plymouth-set-default-theme --list" >&2
      exit 1
    fi
    switch_to "$2"
    rm --recursive --force "$DEST"
    echo "Removed. The boot splash is now $2."
    ;;
  *)
    echo "usage: sudo install.sh [--remove THEME]" >&2
    exit 1
    ;;
esac
