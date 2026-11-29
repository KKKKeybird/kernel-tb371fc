#!/system/bin/sh
# BakaSU also calls this after emulated soft reboot.
exec sh "${0%/*}/service.sh"
