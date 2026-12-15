#!/bin/sh
# Build only. This never writes to the board.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
dest=${1:-build-bridge}
mkdir -p "$dest"
cd "$dest"
git init -q upstream
cd upstream
git fetch --depth 1 https://github.com/arduino/Free-DAP.git 23e96c7ad4e10b0b59ce0e664fe1e0016d8c31ca
git checkout -q --detach FETCH_HEAD
git apply "$here/keyboard.patch"
cd platform/samd11_vcp
case "${LAYOUT:-us}" in
  us) hu=0 ;;
  hu) hu=1 ;;
  *) echo 'Use LAYOUT=us or LAYOUT=hu' >&2; exit 1 ;;
esac
cc -DHUNGARIAN_LAYOUT=$hu -std=c11 -I. "$here/test.c" -o ../../../../test-keyboard
../../../../test-keyboard
make -C make CC="arm-none-eabi-gcc -DHUNGARIAN_LAYOUT=$hu"
