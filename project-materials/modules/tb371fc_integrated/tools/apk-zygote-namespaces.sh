#!/system/bin/sh
# Source from a component after Android has completed its package scan.
apk_zygotes() {
    target=$1
    init_ns=$(readlink /proc/1/ns/mnt) || return 1
    server=$(/data/adb/ksu/bin/busybox pidof system_server) || return 1
    server_ns=$(readlink "/proc/$server/ns/mnt") || return 1
    pids=$(/data/adb/ksu/bin/busybox pidof zygote64 zygote) || return 1
    for apk_pid in $pids; do
        apk_ns=$(readlink "/proc/$apk_pid/ns/mnt") || return 1
        [ "$apk_ns" != "$init_ns" ] && [ "$apk_ns" != "$server_ns" ] || return 1
        # A private or slave covering mount cannot propagate a new bind to PID 1.
        awk -v path="$target" '
            $5 == "/" || $5 == path || index(path, $5 "/") == 1 {
                if (length($5) < longest) next
                longest = length($5)
                shared = 0
                for (i = 7; i <= NF && $i != "-"; i++)
                    if ($i ~ /^shared:/) shared = 1
            }
            END {exit !longest || shared}
        ' "/proc/$apk_pid/mountinfo" || return 1
    done
    printf '%s\n' "$pids"
}
