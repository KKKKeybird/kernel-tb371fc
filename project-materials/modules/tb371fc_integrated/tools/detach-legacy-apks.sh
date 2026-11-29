#!/system/bin/sh
# Older releases mounted these five APKs in init's mount namespace.
set -eu
[ "$(cat /data/vendor/tb371fc/build-id 2>/dev/null)" = TB371FC-HyperOS3-20261103-full ] || exit 0
BB=/data/adb/ksu/bin/busybox
if [ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ]; then
    exec "$BB" nsenter -t 1 -m -- sh "$0"
fi
while read -r apk source; do
    while :; do
        root=$(awk -v apk="$apk" '$5==apk {root=$4} END {print root}' /proc/self/mountinfo)
        [ -n "$root" ] || break
        if [ "$root" != "$source" ]; then
            echo "Unexpected mount on $apk: $root" >&2
            exit 1
        fi
        "$BB" umount -l "$apk"
        echo "Detached legacy APK: $apk"
    done
done <<'MOUNTS'
/system_ext/priv-app/RtMiCloudSDK/RtMiCloudSDK.apk /adb/modules/tb371fc_integrated/components/tb371fc_account_compat/payload/RtMiCloudSDK.apk
/system_ext/priv-app/MiuiSystemUI/MiuiSystemUI.apk /adb/modules/tb371fc_integrated/components/tb371fc_split_compat/payload/MiuiSystemUI.apk
/system_ext/priv-app/Settings/Settings.apk /adb/tb371fc-integrated/pen-icon/Settings.apk
/product/app/MiSound/MiSound.apk /adb/tb371fc-integrated/geq-guard/MiSound.apk
/product/priv-app/MIUISecurityCenterPad/MIUISecurityCenterPad.apk /adb/modules/tb371fc_integrated/components/tb371fc_stock_charge/securitycenter.apk
MOUNTS
