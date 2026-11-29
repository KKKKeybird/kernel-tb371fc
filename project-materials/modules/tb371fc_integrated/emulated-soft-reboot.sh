#!/system/bin/sh
MODDIR=${0%/*}
sh "$MODDIR/tools/detach-legacy-apks.sh" || exit 1
for component in tb371fc_pen_icon tb371fc_geq_guard; do
    [ ! -d "/dev/$component" ] || touch "/dev/$component/stop"
done
# Tell the bridge to release its votes and UI while Android is still running.
runtime=/dev/tb371fc_stock_charge
if [ "$(cat "$runtime/moddir" 2>/dev/null)" = "$MODDIR/components/tb371fc_stock_charge" ]; then
    pid=$(cat "$runtime/pid" 2>/dev/null)
    case "$pid" in ''|*[!0-9]*) exit 0;; esac
    if tr '\000' '\n' < "/proc/$pid/cmdline" 2>/dev/null |
        grep -Fxq "$MODDIR/components/tb371fc_stock_charge/supervisor.sh"; then
        kill -TERM "$pid" 2>/dev/null || true
    fi
fi
