#!/usr/bin/env bash
set -eu
pkg=com.vexwinemu.mali.offline
root=files/imagefs
container=$root/home/xuser-1
adb shell getprop ro.product.cpu.abilist
adb install "$(find dist -name '*.apk' -print -quit)"
adb shell svc wifi disable
adb shell svc data disable
adb shell am start -W -n "$pkg/com.winlator.cmod.MainActivity"
ready() {
    adb shell run-as "$pkg" test -s "$container/.container" &&
    adb shell run-as "$pkg" test -s "$container/.wine/system.reg" &&
    adb shell run-as "$pkg" test -x "$root/opt/proton-10-arm64ec/bin/wine"
}
for i in $(seq 1 120); do
    if ready; then break; fi
    if ! adb shell pidof "$pkg" >/dev/null; then break; fi
    sleep 4
done
if ! ready; then adb logcat -d -s AndroidRuntime:E VexSetup:E ContainerManager:E; exit 1; fi
adb shell run-as "$pkg" cat "$container/.container"
adb shell am force-stop "$pkg"
adb shell am start -W -n "$pkg/com.winlator.cmod.MainActivity"
sleep 5
adb shell pidof "$pkg"
if adb shell run-as "$pkg" test -f "$root/home/xuser-2/.container"; then exit 1; fi
