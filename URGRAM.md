# Urgram new

Unofficial messaging client for iOS, built from the source of
[TelegramMessenger/Telegram-iOS](https://github.com/TelegramMessenger/Telegram-iOS).
It is not affiliated with or endorsed by Telegram. The upstream licences (GPL v2
or later) and copyright notices apply unchanged; see the upstream files.

## Changes from upstream
- Name "Urgram new", bundle id `io.github.o87l.urgramnew`, own app icon.
- Dark theme by default: black, warm surfaces, deep green selection, dark red and pink accents.
- App extensions are not built, and the app starts without an app group (for re-signing on device).
- `.github/workflows/build.yml` builds only when started by hand and publishes no releases.

## Build
Add repository secrets `URGRAM_API_ID` and `URGRAM_API_HASH` (from https://my.telegram.org),
then run the "Build Urgram new" workflow. Without them the build is a compile test and cannot sign in.
