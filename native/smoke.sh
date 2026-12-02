#!/bin/bash
# Emulator smoke test for the APK. Results go to ./smoke/
set -x
APK=native/android/app/build/outputs/apk/release/app-release.apk
PKG=io.github.augusteprincepscivitatis.khatt
mkdir -p smoke
adb install -r "$APK" > smoke/install.txt 2>&1
adb shell pm grant $PKG android.permission.POST_NOTIFICATIONS || true
adb shell appops get $PKG SCHEDULE_EXACT_ALARM > smoke/appops.txt 2>&1 || true
adb logcat -c
adb shell date > smoke/date.txt
adb shell am start -n $PKG/.MainActivity
sleep 30
adb exec-out screencap -p > smoke/1-start.png
sleep 20
adb shell dumpsys notification --noredact > smoke/notif1-full.txt 2>&1 || true
adb shell cmd statusbar expand-notifications; sleep 3; adb exec-out screencap -p > smoke/2-shade.png; adb shell cmd statusbar collapse
adb shell dumpsys alarm > smoke/alarms-full.txt 2>&1 || true
sleep 150
adb shell dumpsys notification --noredact > smoke/notif2-full.txt 2>&1 || true
adb shell cmd statusbar expand-notifications; sleep 3; adb exec-out screencap -p > smoke/3-shade.png; adb shell cmd statusbar collapse
adb shell wm size > smoke/wmsize.txt
read W H < <(adb shell wm size | sed -E 's/.*: ([0-9]+)x([0-9]+).*/\1 \2/')
adb shell input tap $((W*82/100)) $((H*95/100)); sleep 3; adb exec-out screencap -p > smoke/4-words.png
adb shell input keyevent KEYCODE_BACK; sleep 3; adb exec-out screencap -p > smoke/5-back1.png
adb shell input keyevent KEYCODE_BACK; sleep 3; adb exec-out screencap -p > smoke/6-back2.png
adb shell dumpsys activity activities | grep -E "mResumedActivity|topResumedActivity" > smoke/after-back.txt || true
adb logcat -d > smoke/logcat-full.txt 2>&1 || true
grep -E "KHATT-SMOKE|Capacitor|chromium|LocalNotification|AndroidRuntime" smoke/logcat-full.txt > smoke/logcat.txt || true
grep -B2 -A12 "pkg=$PKG" smoke/notif2-full.txt > smoke/notif2.txt || true
grep -B2 -A8 "$PKG" smoke/alarms-full.txt > smoke/alarms.txt || true
ls -l smoke
exit 0
