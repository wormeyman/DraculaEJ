#!/bin/bash
# Take pictures of the boot splash in each state without rebooting, installing
# it or using sudo: preview.sh OUT_DIR [WIDTHxHEIGHT]
#
# Runs the real plymouthd as a pretend root in a private namespace, on an
# invisible X screen. Needs plymouth, gtk3, imagemagick, xorg-server-xvfb and
# xdotool.
set -e

REPO=$(cd "$(dirname "$0")/../.." && pwd)

if [[ -z "$IN_PREVIEW" ]]; then
  [[ -n "$1" ]] || { echo "usage: preview.sh OUT_DIR [WIDTHxHEIGHT]" >&2; exit 1; }
  mkdir --parents "$1"
  IN_PREVIEW=1 exec unshare --map-root-user --mount --mount-proc --net --pid --fork --kill-child \
    "$0" "$(realpath "$1")" "${2:-2560x1440}"
fi

OUT=$1
SIZE=$2

# These mounts exist only inside the namespace; the real files are untouched.
THEMES=/usr/share/plymouth/themes
mount --types tmpfs tmpfs "$THEMES"
cp --recursive "$REPO/plymouth/DraculaEJ" "$THEMES"
mount --types tmpfs tmpfs /etc/plymouth
printf '[Daemon]\nTheme=DraculaEJ\nShowDelay=0\n' > /etc/plymouth/plymouthd.conf

# The boot image has only the freetype text plugin, so hide the other one.
mount --bind /dev/null /usr/lib/plymouth/label-pango.so

# The home folder is the real one. Keep the font cache out of it, or a test with
# missing fonts leaves other apps without text.
export XDG_CACHE_HOME="$OUT/cache"

export DISPLAY=:97
unset WAYLAND_DISPLAY XAUTHORITY
mkdir --parents /tmp/.X11-unix
mount --types tmpfs tmpfs /tmp/.X11-unix
# Without RANDR off, GTK sees a 1280x1024 monitor whatever the screen size.
Xvfb "$DISPLAY" -screen 0 "${SIZE}x24" -ac -noreset -extension RANDR -nolock >"$OUT/xvfb.log" 2>&1 </dev/null &
for ((i = 0; i < 50; i++)); do
  xdotool getdisplaygeometry >/dev/null 2>&1 && break
  sleep 0.1
done
xdotool getdisplaygeometry >/dev/null || { cat "$OUT/xvfb.log" >&2; exit 1; }

# plymouthd wants a terminal, so script gives it a pretend one.
export PLY_DEBUG_LOG="$OUT/debug.log" PLY_PID_FILE="$OUT/pid"
script --quiet --command 'plymouthd --no-daemon --debug --debug-file="$PLY_DEBUG_LOG" \
  --no-boot-log --pid-file="$PLY_PID_FILE" --graphical-boot --ignore-serial-consoles \
  --mode=boot --tty="$(tty)" --kernel-command-line=splash' /dev/null >"$OUT/plymouthd.log" 2>&1 </dev/null &
sleep 1
plymouth show-splash
sleep 1
# There is no window manager here, so give the splash the keyboard by hand.
xdotool search --onlyvisible --class plymouthd windowfocus %@

shot() { import -window root "$OUT/$1.png"; }
PROMPT="Please enter passphrase for disk Example_SSD_500GB (root):"
MESSAGE="Checking the disk, this may take a minute"

sleep 2; shot 1-splash
sleep 0.3; shot 2-splash-later
timeout 20 plymouth ask-for-password --prompt="$PROMPT" >"$OUT/typed.txt" &
ASK=$!
sleep 1; shot 3-prompt-empty
xdotool type --delay 60 "bats-and-moon"
sleep 1; shot 4-prompt-typed
xdotool key --delay 60 BackSpace BackSpace
sleep 1; shot 5-prompt-backspace
xdotool key Return
wait "$ASK" || { echo "The prompt never returned." >&2; exit 1; }
sleep 1; shot 6-after-prompt
plymouth display-message --text="$MESSAGE"
sleep 1; shot 7-message
plymouth hide-message --text="$MESSAGE"
sleep 1; shot 8-message-hidden
timeout 3 plymouth ask-for-password >/dev/null &
sleep 1; shot 9-prompt-no-text
plymouth quit

TYPED=$(cat "$OUT/typed.txt")
if [[ "$TYPED" != "bats-and-mo" ]]; then
  echo "The prompt returned '$TYPED', not 'bats-and-mo'." >&2
  exit 1
fi
echo "Passed. Pictures are in $OUT."
